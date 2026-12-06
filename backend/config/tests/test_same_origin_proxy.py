"""Real local HTTP proxy verification; does not verify Render's edge rewrites."""

import json
from http.client import HTTPConnection
from http.cookiejar import CookieJar
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPCookieProcessor, Request, build_opener

import pytest
from PIL import Image

from apps.users.tests.test_profile_and_subscription import client_user as client_user


@pytest.fixture
def same_origin(live_server):
    upstream = urlsplit(live_server.url)
    index = Path(__file__).resolve().parents[3] / "frontend/dist/index.html"

    class Proxy(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def forward(self):
            if not self.path.startswith("/api/"):
                body = index.read_bytes() if index.exists() else b"<div id='root'></div>"
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            connection = HTTPConnection(upstream.hostname, upstream.port, timeout=20)
            try:
                headers = {k: v for k, v in self.headers.items() if k.lower() != "connection"}
                body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                connection.request(self.command, self.path, body=body, headers=headers)
                response = connection.getresponse()
                body = response.read()
                self.send_response(response.status)
                for name, value in response.getheaders():
                    if name.lower() not in {"transfer-encoding", "connection", "content-length"}:
                        self.send_header(name, value)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            finally:
                connection.close()

        do_GET = do_POST = do_PATCH = do_DELETE = forward

    server = ThreadingHTTPServer(("localhost", 0), Proxy)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://localhost:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


@pytest.mark.django_db(transaction=True)
def test_session_csrf_methods_multipart_and_spa(same_origin, client_user, settings):
    settings.PRIVATE_PROFILE_STORAGE = "postgresql"
    browser = build_opener(HTTPCookieProcessor(CookieJar()))

    def request(path, method="GET", data=None, token=None, content_type="application/json"):
        headers = {"Content-Type": content_type}
        if token:
            headers["X-CSRFToken"] = token
        encoded = json.dumps(data).encode() if isinstance(data, dict) else data
        try:
            return browser.open(
                Request(same_origin + path, data=encoded, headers=headers, method=method),
                timeout=20,
            )
        except HTTPError as error:
            return error

    assert request("/mis-viajes").status == 200
    assert request("/cancelaciones/1").status == 200
    token = json.load(request("/api/v1/auth/csrf/"))["csrf_token"]
    payload = {"email": client_user.email, "password": "ClaveSeguraCliente2026!"}
    assert request("/api/v1/auth/login/", "POST", payload).status == 403
    assert request("/api/v1/auth/login/", "POST", payload, token).status == 200
    renewed = json.load(request("/api/v1/auth/csrf/"))["csrf_token"]
    assert renewed != token
    assert request("/api/v1/auth/profile/").status == 200
    assert (
        request("/api/v1/auth/profile/", "PATCH", {"news_subscribed": True}, renewed).status == 200
    )
    # DELETE is forwarded unchanged and still requires CSRF and ownership.
    assert (
        request("/api/v1/sales/wallet/payment-methods/999999/", "DELETE", token=renewed).status
        == 404
    )
    image = BytesIO()
    Image.new("RGB", (8, 8)).save(image, "PNG")
    body = (
        b'--alas-boundary\r\nContent-Disposition: form-data; name="image"; '
        b'filename="avatar.png"\r\n'
        b"Content-Type: image/png\r\n\r\n" + image.getvalue() + b"\r\n--alas-boundary--\r\n"
    )
    result = request(
        "/api/v1/auth/profile/",
        "PATCH",
        body,
        renewed,
        "multipart/form-data; boundary=alas-boundary",
    )
    assert result.status == 200, result.read()
    from django.urls import get_resolver

    from apps.users.views import ProfileAvatarView

    route = next(
        p
        for p in get_resolver().url_patterns
        if getattr(p.callback, "view_class", None) is ProfileAvatarView
    )
    response = request("/" + str(route.pattern))
    assert response.status == 200
    assert response.headers["Cache-Control"] == "private, no-store"
    assert response.read().startswith(b"\x89PNG")
    # Download an actual authenticated boarding pass through the same proxy.
    from datetime import timedelta
    from decimal import Decimal
    from zoneinfo import ZoneInfo

    from django.utils import timezone

    from apps.flights.catalogo import cargar_catalogo
    from apps.flights.models import Ciudad
    from apps.flights.services import programar_vuelo
    from apps.sales.checkin import confirm_checkin
    from apps.sales.services import comprar_tiquetes
    from apps.sales.tests.test_hu015_history import _viajero_payload
    from apps.users.models import User
    from apps.wallets.services import depositar

    cargar_catalogo()
    admin = User.objects.create(email="proxy-admin@example.invalid", role="ADMINISTRADOR")
    departure = (timezone.now() + timedelta(hours=18)).astimezone(ZoneInfo("America/Bogota"))
    flight = programar_vuelo(
        origen_id=Ciudad.objects.get(nombre="Pereira").pk,
        destino_id=Ciudad.objects.get(nombre="Bogotá").pk,
        fecha_salida=departure.date(),
        hora_salida=departure.time().replace(second=0, microsecond=0),
        costo_persona_economica=Decimal("150000"),
        costo_persona_primera=Decimal("250000"),
        actor=admin,
    )
    depositar(client_user.wallet.pk, Decimal("200000"))
    purchase = comprar_tiquetes(
        cliente=client_user,
        vuelo_id=flight.pk,
        viajeros_data=_viajero_payload(),
        accepted_total="150000",
    )
    ticket = purchase.tiquetes.get()
    confirm_checkin([ticket.pk], actor=client_user)
    pdf = request(f"/api/v1/sales/tickets/{ticket.pk}/boarding-pass/")
    assert pdf.status == 200
    assert pdf.headers["Content-Type"] == "application/pdf"
    assert pdf.headers["Cache-Control"] == "private, no-store"
    assert pdf.read().startswith(b"%PDF-")
    assert request("/api/v1/auth/logout/", "POST", {}, renewed).status == 200
    assert request("/api/v1/auth/profile/").status in (401, 403)
