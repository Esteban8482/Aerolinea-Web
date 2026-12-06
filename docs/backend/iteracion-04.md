# Entrega de Iteración 04 y Nivelación del Enunciado

Fecha: 2026-12-03. Rama: `iteracion-04`.

La entrega original del 2026-12-03 registró la implementación autorizada por el usuario de las fases del plan de Iteración 4 excepto HU-021 (incorporada posteriormente en el complemento al final), junto con los ajustes de alineación frente a `docs/Proyecto_Lab_Soft_2026-02.pdf`, `docs/ERS.pdf`, `docs/er.pdf` y `docs/Diagramas de Clases.pdf`.

## 1. Alcance implementado

| Bloque / HU | Componentes Backend | Componentes Frontend | Pruebas incorporadas |
|---|---|---|---|
| **Fase 1.1 — Perfil editable y suscripción** (`RF-USU-06/10/11/12`, PDF pág. 3) | `users.0009_user_suscrito_noticias_en`, `ProfileUpdateSerializer`, `update_user_profile`, `PATCH /api/v1/auth/profile/` y descarga privada `GET /api/v1/auth/profile/avatar/`. | Edición de perfil para `CLIENTE` y completado de registro para `ADMINISTRADOR` + suscripción/baja a noticias en `ProfilePage.tsx`. | `apps/users/tests/test_profile_and_subscription.py` |
| **Fase 1.2 — Imágenes alusivas y rutas de regreso** (`RF-ADM-15`, `DEC-30` / `P-06`) | `flights.0005_imagenes_noticias_y_rutas_regreso`: `Ciudad.imagen_url`, `Vuelo.imagen_url`, `NoticiaVuelo.promotion` y carga idempotente de las 25 rutas internacionales inversas. | Banners SVG locales en `frontend/public/destinations/` integrados en `HomePage.tsx`, `NewsPage.tsx` y `RecommendationsPage.tsx`. | `apps/communications/tests/test_hu018_hu019_news_and_messaging.py` |
| **Fase 1.3 — Mapa gráfico de cabina** (`RF-CHK-04`, HU-016/017, PDF pág. 4) | Reutiliza `GET /api/v1/sales/flights/{id}/seats/` y cambio transaccional de silla. | Nuevo componente `CabinSeatMap.tsx` (disposición `A B C` — pasillo — `D E F`, leyenda de estados, `espacio_extra` y diálogo `<Dialog>`) integrado en `SeatManager.tsx` y `ProfilePage.tsx`. | Cubierto en build TypeScript/Vite y suites de sillas existentes. |
| **HU-011 — Retiro de billetera con segundo factor** (`DEC-29` / `P-05`, `RF-GFI-06/07`, `RNF-SEG-07/09`) | `wallets.0007_withdrawalchallenge`, `retirar()`, `request_withdrawal_challenge()`, `confirm_withdrawal()`, `process_withdrawal_emails` en `run_background_tasks.py`, `POST /api/v1/sales/wallet/withdraw/challenge/` y `POST /api/v1/sales/wallet/withdraw/`. | Pestaña «Retirar dinero (2FA)» en `WalletPanel.tsx` con validación de saldo, solicitud de OTP de 6 dígitos e `Idempotency-Key`. | `apps/wallets/tests/test_withdrawals.py` (incluye prueba de concurrencia PostgreSQL retiro vs. compra). |
| **HU-015 — Historial unificado de operaciones** (`RF-COM-23`, `RF-CHK-09`, `RNF-SEG-12`) | `apps/sales/history.py`: `GET /api/v1/sales/history/` y `GET /api/v1/sales/history/{kind}/{pk}/` con filtros combinables (`categoria`, `estado`, `fecha_desde`, `fecha_hasta`, `vuelo`), auto-liberación de reservas vencidas y banderas temporales de acciones. | Historial unificado con pestañas, barra de filtros, estado explícito de check-in, descarga directa de PDF y diálogos de confirmación en `ProfilePage.tsx` (`/mis-viajes` y `/historial`). | `apps/sales/tests/test_hu015_history.py` |
| **HU-018 — Gestión de noticias y promociones** (`RF-NOT-01..04`, `RF-ADM-14/17`) | Enlace `NoticiaVuelo.promotion`, aviso en outbox a usuarios suscritos al publicar promoción y respuesta enriquecida en `GET /api/v1/sales/flight-news/` excluyendo vuelos cancelados/realizados/pasados. | Nueva página `NewsPage.tsx` (`/noticias`), sección destacada en `HomePage.tsx`, control de suscripción y paso directo a reserva/compra. | `apps/communications/tests/test_hu018_hu019_news_and_messaging.py` |
| **HU-019 — Mensajería con administradores** (`RF-NOT-05/06`, `DEC-13`) | Nueva app `apps/communications` (`Conversation`, `Message`, `MessageReplyNotification`, comando `process_message_notifications` en worker y endpoints bajo `/api/v1/communications/conversations/`). | Nueva página `MessagesPage.tsx` (`/mensajes`) diferenciada para `CLIENTE` y `ADMINISTRADOR`, con bloqueo a visitantes. | `apps/communications/tests/test_hu018_hu019_news_and_messaging.py` |
| **HU-020 — Recomendaciones de vuelos** (`RF-REC-01..08`, `RNF-SEG-02`) | `sales.0012_historialbusqueda_ciudades`, captura normalizada en búsqueda de clientes y `apps/flights/recommendations.py` (`GET /api/v1/flights/recommendations/` exclusivo para `CLIENTE` con fallback sin historial). | Nueva página `RecommendationsPage.tsx` (`/recomendaciones`), sección personalizada en `HomePage.tsx` y eliminación de doble consulta en búsqueda desde portada. | `apps/flights/tests/test_hu020_recommendations.py` |

**Exclusión histórica (2026-12-03):** HU-021 no se incluyó en aquella entrega. La solicitud posterior autoriza su implementación en la rama acumulada; véase la entrega complementaria al final de este documento.

## 2. Comandos de migración, worker y verificación

Con Docker Desktop activo (mediante `.\dev.ps1` o `docker compose up -d --wait backend worker`):

```powershell
docker compose exec -T backend python manage.py migrate --noinput
docker compose exec -T backend python manage.py check
docker compose exec -T backend python manage.py makemigrations --check --dry-run
docker compose exec -T backend ruff check .
docker compose exec -T backend ruff format --check .
docker compose exec -T -e DJANGO_SETTINGS_MODULE=config.settings.test backend pytest --cov=apps --cov-report=term-missing --cov-fail-under=70
docker compose exec -T -e DJANGO_SETTINGS_MODULE=config.settings.test backend python manage.py spectacular --validate --fail-on-warn --file /tmp/schema.yaml
```

Nuevos procesadores periódicos ya incorporados automáticamente en `python manage.py run_background_tasks`:
- `process_withdrawal_emails` (códigos 2FA de retiros HU-011)
- `process_message_notifications` (avisos de respuesta de administrador HU-019)

## HU-021 — Subsequent cumulative delivery

The later explicit request adds the deterministic Spanish support chatbot on `deploy/render`,
including read-only commercial catalogue integration, multi-turn search, role-aware guidance,
CSRF-protected session API, persistent limits, accessible React widget and existing search
hydration. No new database models, production services or environment variables are required.
[HU-021](HU-021.md) records contracts, implementation, verification and acceptance status.
The original exclusion and earlier evidence above remain historical.
