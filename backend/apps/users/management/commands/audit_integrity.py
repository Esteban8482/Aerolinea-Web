"""Status-aware, bounded, read-only domain integrity audit. Never repairs records."""

import json
from collections import Counter, defaultdict
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.models import Case, Count, DecimalField, F, Sum, Value, When, Window
from django.db.models.functions import Coalesce
from django.utils import timezone

from apps.flights.models import Vuelo
from apps.sales.models import Compra, JourneyNotification, Reserva, Viajero
from apps.users.models import User
from apps.users.validators import birth_date
from apps.wallets.models import MovimientoBilletera, Wallet


class Command(BaseCommand):
    help = "Auditoría de integridad de solo lectura, sin datos personales ni reparaciones."

    def add_arguments(self, parser):
        parser.add_argument("--json", action="store_true", dest="as_json")

    def handle(self, *args, **options):
        self.findings = {}
        # CLI owns a consistent PostgreSQL snapshot and enforces read-only access in SQL.
        nested = connection.in_atomic_block
        with transaction.atomic():
            if not nested:
                with connection.cursor() as cursor:
                    cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            self.inspect()
        report = {
            "violations": sum(
                v["count"] for v in self.findings.values() if v["severity"] == "error"
            ),
            "findings": list(self.findings.values()),
        }
        if options["as_json"]:
            self.stdout.write(json.dumps(report, sort_keys=True))
        else:
            self.stdout.write("Integrity audit (read only)")
            for finding in report["findings"]:
                self.stdout.write(f"{finding['severity']}: {finding['code']}: {finding['count']}")
            self.stdout.write(f"Confirmed violations: {report['violations']}")
        if report["violations"]:
            raise CommandError("Se detectaron violaciones de integridad.", returncode=1)

    def flag(self, code, pk=None, severity="error", count=1):
        item = self.findings.setdefault(
            code, {"code": code, "severity": severity, "count": 0, "sample_ids": []}
        )
        item["count"] += count
        if pk is not None and len(item["sample_ids"]) < 10:
            item["sample_ids"].append(pk)

    def inspect(self):
        now = timezone.now()
        roots = User.objects.filter(role="ROOT")
        if roots.count() != 1:
            self.flag("root_count")
        for user in User.objects.only("pk", "role", "root_id", "birth_date").iterator(
            chunk_size=500
        ):
            if user.role not in User.Role.values or (user.role == "ROOT") != bool(user.root_id):
                self.flag("account_role", user.pk)
            if user.birth_date or user.role == "CLIENTE":
                try:
                    birth_date(user.birth_date, minimum=18 if user.role != "ROOT" else 0)
                except ValidationError:
                    self.flag("account_birth_date", user.pk)
        for traveler in Viajero.objects.only("pk", "fecha_nacimiento").iterator(chunk_size=500):
            try:
                birth_date(traveler.fecha_nacimiento)
            except ValidationError:
                self.flag("traveler_birth_date", traveler.pk)
        money_field = DecimalField(max_digits=20, decimal_places=2)
        wallets = Wallet.objects.select_related("user").annotate(
            recorded=Coalesce(
                Sum(
                    Case(
                        When(
                            movimientos__tipo__in=["COMPRA", "RETIRO"],
                            then=-F("movimientos__valor"),
                        ),
                        default=F("movimientos__valor"),
                        output_field=money_field,
                    )
                ),
                Value(Decimal("0")),
                output_field=money_field,
            )
        )
        for wallet in wallets.iterator(chunk_size=500):
            if wallet.user.role != "CLIENTE":
                self.flag("legacy_noncustomer_wallet", wallet.pk)
            if wallet.balance != wallet.recorded or wallet.balance < 0:
                self.flag("wallet_balance", wallet.pk)
        signed = Case(
            When(tipo__in=["COMPRA", "RETIRO"], then=-F("valor")),
            default=F("valor"),
            output_field=money_field,
        )
        ledger = MovimientoBilletera.objects.annotate(
            expected=Window(
                expression=Sum(signed), partition_by=[F("wallet_id")], order_by=F("pk").asc()
            )
        ).exclude(saldo_resultante=F("expected"))
        for movement in ledger.only("pk").iterator(chunk_size=500):
            self.flag("movement_running_balance", movement.pk)
        purchases = Compra.objects.select_related("debit__wallet").prefetch_related(
            "tiquetes__vuelo__ruta",
            "tiquetes__refund__wallet",
            "tiquetes__replacement_of__vuelo",
            "tiquetes__replacement",
        )
        for purchase in purchases.iterator(chunk_size=100):
            tickets = list(purchase.tiquetes.all())
            if purchase.debit_id is None:
                self.flag("legacy_purchase_without_debit", purchase.pk, severity="warning")
            else:
                debit = purchase.debit
                if (
                    debit.tipo != "COMPRA"
                    or debit.wallet.user_id != purchase.cliente_id
                    or debit.valor != purchase.valor_pagado
                ):
                    self.flag("purchase_debit", purchase.pk)
                original = sum(
                    (t.precio_pagado for t in tickets if not t.replacement_of_id), Decimal("0")
                )
                if original != debit.valor:
                    self.flag("ticket_financial_attribution", purchase.pk)
                refunds = sum((t.refund.valor for t in tickets if t.refund_id), Decimal("0"))
                if refunds > debit.valor:
                    self.flag("cumulative_refunds", purchase.pk)
                for ticket in tickets:
                    if ticket.refund_id and (
                        ticket.refund.tipo != "REEMBOLSO"
                        or ticket.refund.wallet_id != debit.wallet_id
                        or ticket.refund.valor != ticket.precio_pagado
                    ):
                        self.flag("ticket_refund_attribution", ticket.pk)
            by_id = {ticket.pk: ticket for ticket in tickets}

            def original_id(ticket, by_id=by_id):
                seen = set()
                while ticket.replacement_of_id in by_id:
                    if ticket.pk in seen:
                        self.flag("replacement_cycle", ticket.pk)
                        return ticket.pk
                    seen.add(ticket.pk)
                    ticket = by_id[ticket.replacement_of_id]
                return ticket.pk

            for ticket in tickets:
                if ticket.refund_id and (
                    ticket.estado != "CANCELADO" or hasattr(ticket, "replacement")
                ):
                    self.flag("refund_and_replacement", ticket.pk)
                if ticket.replacement_of_id:
                    parent = ticket.replacement_of
                    if (
                        parent.compra_id != ticket.compra_id
                        or parent.viajero_id != ticket.viajero_id
                        or parent.precio_pagado != ticket.precio_pagado
                        or parent.clase != ticket.clase
                        or parent.vuelo.ruta_id != ticket.vuelo.ruta_id
                        or ticket.numero_cambios_silla < parent.numero_cambios_silla
                        or parent.estado != "CANCELADO"
                        or parent.refund_id
                    ):
                        self.flag("replacement_lineage", ticket.pk)
            by_traveler = defaultdict(list)
            for ticket in tickets:
                if ticket.estado == "ACTIVO" and ticket.vuelo.estado == "PROGRAMADO":
                    by_traveler[ticket.viajero_id].append(ticket)
            if purchase.tipo_trayecto == "COMPLETO":
                for active in by_traveler.values():
                    if len(active) == 2:
                        # Preserve outbound/return order after relocation.
                        active.sort(key=original_id)
                        a, b = active
                        if (
                            b.vuelo.salida_utc <= a.vuelo.llegada_utc
                            or a.vuelo.ruta.origen_id != b.vuelo.ruta.destino_id
                            or a.vuelo.ruta.destino_id != b.vuelo.ruta.origen_id
                        ):
                            self.flag("active_itinerary_chronology", purchase.pk)
        reservations = Reserva.objects.select_related(
            "vuelo__ruta", "vuelo_regreso__ruta"
        ).prefetch_related("viajeros_reserva__viajero", "compras_derivadas")
        for reservation in reservations.iterator(chunk_size=200):
            conversions = list(reservation.compras_derivadas.all())
            if len(conversions) > 1 or (reservation.estado == "COMPRADA") != bool(conversions):
                self.flag("reservation_conversion", reservation.pk)
            if conversions and (
                conversions[0].cliente_id != reservation.cliente_id
                or conversions[0].tipo_trayecto != reservation.tipo_trayecto
            ):
                self.flag("conversion_ownership", reservation.pk)
            if reservation.estado == "VIGENTE" and reservation.limite_vigencia > now:
                a, b = reservation.vuelo, reservation.vuelo_regreso
                if (reservation.tipo_trayecto == "COMPLETO") != bool(b) or (
                    b
                    and (
                        a.ruta.origen_id != b.ruta.destino_id
                        or a.ruta.destino_id != b.ruta.origen_id
                        or b.salida_utc <= a.llegada_utc
                    )
                ):
                    self.flag("live_reservation_itinerary", reservation.pk)
                people = [row.viajero for row in reservation.viajeros_reserva.all()]
                if any(
                    not any(person.es_mayor_de_edad(leg.fecha_salida) for person in people)
                    for leg in [a] + ([b] if b else [])
                ):
                    self.flag("reservation_adult_companion", reservation.pk)
            if reservation.estado == "VIGENTE" and reservation.limite_vigencia <= now:
                self.flag("overdue_unprocessed_reservation", reservation.pk, severity="warning")
            count = len(reservation.viajeros_reserva.all())
            if not 1 <= count <= 5:
                self.flag("reservation_traveler_count", reservation.pk)
        self.inventory(now)
        for job in (
            JourneyNotification.objects.filter(
                boarding_pass=True, sent_at__isnull=True, cancelled_at__isnull=True
            )
            .select_related("ticket__vuelo")
            .iterator(chunk_size=200)
        ):
            ticket = job.ticket
            if (
                not ticket
                or ticket.estado != "ACTIVO"
                or ticket.estado_checkin != "CONFIRMADO"
                or ticket.vuelo.estado == "CANCELADO"
            ):
                self.flag("pending_boarding_pass", job.pk)
            elif ticket.vuelo.salida_utc <= now:
                self.flag("overdue_boarding_pass_notification", job.pk, severity="warning")
        from apps.sales.models import CancellationResolution

        for resolution in CancellationResolution.objects.prefetch_related("tickets").iterator(
            chunk_size=200
        ):
            tickets = list(resolution.tickets.all())
            if resolution.status == "PENDING" and (
                resolution.resolved_at is not None
                or not any(t.estado == "PENDIENTE_RESOLUCION" for t in tickets)
            ):
                self.flag("pending_resolution", resolution.pk)
            if resolution.status != "PENDING" and (
                resolution.resolved_at is None
                or any(t.estado == "PENDIENTE_RESOLUCION" for t in tickets)
            ):
                self.flag("resolved_cancellation", resolution.pk)
            if resolution.status == "RELOCATED" and not resolution.destination_id:
                self.flag("relocation_destination", resolution.pk)

    def inventory(self, now):
        claims = Counter()
        for reservation in (
            Reserva.objects.filter(estado="VIGENTE")
            .annotate(people=Count("viajeros_reserva"))
            .iterator(chunk_size=500)
        ):
            for leg in (reservation.vuelo_id, reservation.vuelo_regreso_id):
                if leg:
                    claims[leg, reservation.clase] += reservation.people
        flights = Vuelo.objects.prefetch_related("sillas", "tiquetes__silla", "tiquetes__viajero")
        for flight in flights.iterator(chunk_size=100):
            tickets = list(flight.tiquetes.all())
            seats = list(flight.sillas.all())
            active = [t for t in tickets if t.estado == "ACTIVO"]
            assigned = Counter(t.silla_id for t in active)
            if any(count > 1 for count in assigned.values()):
                self.flag("duplicate_active_seat", flight.pk)
            for ticket in tickets:
                if ticket.silla.vuelo_id != flight.pk or ticket.silla.clase != ticket.clase:
                    self.flag("ticket_seat_class", ticket.pk)
                if ticket.estado_checkin == "CONFIRMADO" and (
                    ticket.fecha_checkin is None
                    or ticket.estado != "ACTIVO"
                    or flight.estado == "CANCELADO"
                ):
                    self.flag("ticket_checkin", ticket.pk)
                if ticket.estado_checkin == "PENDIENTE" and ticket.fecha_checkin is not None:
                    self.flag("stale_checkin_time", ticket.pk)
            if flight.estado != "PROGRAMADO":
                continue  # Historical seats/capacity are not current availability claims.
            if (
                len(seats) != flight.capacidad_total
                or flight.cupos_primera_clase + flight.cupos_economica != flight.capacidad_total
            ):
                self.flag("flight_capacity", flight.pk)
            for cabin, total, available in [
                ("ECONOMICA", flight.cupos_economica, flight.cupos_disponibles_economica),
                ("PRIMERA_CLASE", flight.cupos_primera_clase, flight.cupos_disponibles_primera),
            ]:
                expected = total - sum(t.clase == cabin for t in active) - claims[flight.pk, cabin]
                if expected != available or not 0 <= available <= total:
                    self.flag("flight_inventory", flight.pk)
                if sum(s.clase == cabin for s in seats) != total:
                    self.flag("seat_inventory_class", flight.pk)
            for seat in seats:
                if (seat.estado == "OCUPADA") != bool(assigned[seat.pk]):
                    self.flag("seat_occupancy", seat.pk)
            groups = defaultdict(list)
            for ticket in active:
                groups[ticket.compra_id].append(ticket)
            for group in groups.values():
                if not any(t.viajero.es_mayor_de_edad(flight.fecha_salida) for t in group):
                    self.flag("adult_companion", flight.pk)
