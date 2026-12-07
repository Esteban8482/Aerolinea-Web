# Final backend integrity hardening and ROOT isolation

Authorized cumulative branch: `deploy/render`; reference `59e498529741acafe907e581627d9027f9ce0242`.
The user's 2026-12-06 implementation request supersedes only the affected earlier contracts.
No team approval, deployed acceptance, production audit or remote CI execution is inferred.

## Confirmed defects corrected

- Public/overridden-permission APIs admitted authenticated ROOT. A default-deny boundary now
  applies both before dispatch in middleware and inside the shared DRF view bases. Guest
  tokens, technical privileges and query parameters cannot bypass it.
- Administrator creation discarded `phone` and created an unrelated wallet. Supplied phones
  now persist; account, notification and administration audit remain atomic without a wallet.
- Administrator management lacked details, editing, status changes and usable response fields.
  Lifecycle mutations now lock/recheck actor and target, retain history and revoke access.
- Traveler dates only rejected future birthdays; age 121+ and meaningless personal fields
  could enter commercial services. Shared semantic validation now covers HTTP, models and
  reservation/purchase services, including emergency contacts and real Unicode names.
- Unrestricted cabin choice compared money strings lexicographically. It now compares Decimal
  prices at one response timestamp and validates flight/promotion amounts against model precision.
- Duplicate route creation updated existing routes; PATCH bypassed inventory transactions.
  Creation now returns 409, updates use the shared inventory lock, and live reservations block
  deactivation. Existing flights keep their duration/arrival snapshots and historical identity.
- Reprogramming checked chronology but could retain a group with no adult at the new departure.
  Unpaid incompatible groups are explicitly released/notified; paid groups enter the existing
  buyer-resolution workflow. Refunds also invalidate check-in state and pending PDF notifications.
- Reservation conversion and quotes accepted contradictory fields that were discarded. Strict
  forms now separate direct operations from reservation-derived data.
- Chatbot availability tested outbound and inbound independently. It now shares the existing
  read-only flight-search implementation and requires a compatible inverse-route UTC pair.

No email template or boarding-pass layout was redesigned. No financial storage was widened,
no historical commercial/audit record was deleted, and no external dependency/service was added.

## ROOT permission matrix

| Area | ROOT access |
|---|---|
| CSRF; current session; explicit activity; logout | Allowed through existing endpoints |
| Login/recovery/reset | Own identity only; changing to another identity requires logout |
| Own profile | Read-only security-page data; profile writes and avatar access denied |
| Own password | Existing current/new/confirmation endpoint |
| Administrator management | List/search/detail/create/edit/reset credentials/deactivate/reactivate |
| Health check | Preserved |
| Commercial flights/details/search/cities/routes/catalogue/promotions/news | 403 |
| Reference selectors; customer history/recommendations; support; chatbot | 403 |
| Wallet, methods, deposits, withdrawals; bookings, cancellations, resolutions | 403 |
| Seats, guest check-in and boarding passes, including an authenticated ROOT with a guest token | 403 |
| Unrelated registration/profile mutations and documentation APIs | 403 |

`apps/users/root_access.py` names the permitted view classes and methods explicitly. Default
DRF permissions alone are not relied on. Normal anonymous public access and customer/admin
permissions remain. The registered-route integration test traverses URL includes and checks
prohibited methods directly, rather than only examining navigation links.

React restricts ROOT to `/administradores` and `/perfil`; all other application URLs redirect
to administrator management before those pages mount. Header links and chatbot controls stay
excluded; logout and own-password management remain usable.

## HU-009 lifecycle and contracts

| Method and endpoint | Contract |
|---|---|
| GET `/api/v1/users/administrators/` | Paginated (20); `q` up to 150 characters; `active=true/false/all`; `page` |
| POST `/api/v1/users/administrators/` | Existing strict creation; no wallet; notification pending |
| GET `/api/v1/users/administrators/{id}/` | Administrator details only |
| PATCH `/api/v1/users/administrators/{id}/` | Supplied names, surname, document type/number, phone; email immutable |
| POST `/api/v1/users/administrators/{id}/deactivate/` | `{"confirmed":true}`; logical `is_active=False` |
| POST `/api/v1/users/administrators/{id}/reactivate/` | `{"confirmed":true}`; fresh authentication required |
| POST `/api/v1/users/administrators/password/` | Existing admin ID/new password/confirmation contract |

Management responses contain only ID, email, names, document type/number, phone, active status
and business role. They exclude passwords, tokens, staff/superuser privileges and customer data.
Creation retains previously optional profile fields for compatibility; supplied values are
validated. New status/edit controls use the existing ROOT panel and accessible confirmation dialogs.

Mutations share ROOT → administrator row-lock order; actor/target roles and active status are
rechecked. Credential changes and status operations revoke tracked Django sessions and
supersede unconsumed recovery/verification credentials in the same transaction. Reactivation
never restores sessions or tokens. Inactive authentication/recovery remains rejected through
existing account services. Successful and denied lifecycle actions use AdministrationEvent;
`users.0011_administrator_lifecycle` extends its choices without rewriting historical events.

New management scopes reuse HU-009 conventions: 10 mutations per ROOT/hour and 20 per
origin/hour, separately scoped by operation. Existing creation and ROOT-password limits remain.
All POST/PATCH mutations retain session authentication and CSRF requirements.

Legacy noncustomer wallets are reported by the audit, not removed. Cleanup or disposition of
any existing balances/movements needs separate authorization.

## Shared semantic rules

`apps/users/validators.py` is shared by account/traveler serializers, model validation and
commercial domain services. Customers and supplied administrator birth dates require ages
18–120; travelers allow 0–120. Dates cannot be future/impossible; age is calculated against
calendar birthdays. Adult accompaniment remains evaluated separately for every departure.

Required personal fields reject blank values, controls and numeric-only names. Legitimate
Unicode letters, accents, compound names, apostrophes and hyphens remain allowed. Phones
accept international `+`, spaces, parentheses, dots and hyphens with 7–15 digits; optional
phones can remain blank. Emergency contacts use the same rules. Documents normalize Unicode,
spacing and case while preserving alphanumeric formats and permitted separators. No global
identity uniqueness constraint was added.

Django model validation exceptions become the existing controlled DRF 400 error envelope.
The financial money validator rejects negative/zero, nonfinite, excess fractional precision
and unrepresentable values; flight/promotion validation also uses their actual DecimalFields.

## Commercial contracts and invariants

Direct purchase requires flight, explicit cabin, travelers and accepted total. Existing trip
and optional return-flight fields retain their meaning. Conversion accepts reservation ID
and accepted total; itinerary/class/travelers are loaded from that reservation. Contradictory
or unexpected request fields are rejected before commercial writes. The quote endpoint follows
the same distinction, preserving `passenger_count` for direct frontend quotes and requiring
an explicit cabin. Reservation creation rejects purchase-only/privileged fields.

Business rules remain: five participations per customer/flight, normalized identity exclusion,
adult accompaniment per leg, active-route eligibility, inverse round-trip routes and strict
UTC chronology, existing expiry/cutoff boundaries, promotion eligibility, atomic inventory,
original debit attribution, idempotent purchase/conversion/cancellation/refund and unchanged
paid-price history. Route closure does not cancel/refund paid obligations or alter flights.

The financial regression races an actual purchase against OTP withdrawal. Inventory races
use real live reservations to fill 124 of 125 economy places before competing for the last
place. Route closure races creation/reservation/purchase under the same inventory lock.
Administrator reset/deactivation races preserve inactive status and revoke old access.

## Read-only integrity command

```bash
python manage.py audit_integrity
python manage.py audit_integrity --json
```

The standalone command uses a repeatable-read, read-only PostgreSQL transaction. It never
repairs data. It reports bounded sample IDs/counts and codes, without personal information,
credentials, tokens or payment numbers. Confirmed violations return exit 1; warnings alone
retain exit 0. JSON is written to stdout and command failure diagnostics to stderr.

Checks cover ROOT/roles; account/traveler ages; legacy noncustomer wallets; wallet net and
running movement balances; purchase/debit/ticket attribution; refunds; active seat assignment
and class/flight consistency; capacity/live holds; conversion ownership/state; check-in;
replacement lineage; cancellation resolutions; live reservation and active round-trip
chronology/adult groups; and pending boarding-pass eligibility. Iterators, aggregates, window
queries and batched prefetches avoid per-record relation lookups.

Completed/cancelled flights are excluded from current inventory accounting. Overdue holds
are reported as unprocessed work and still counted until the expiration workflow releases
them. Eligible boarding-pass mail delayed until after departure/completion is historical
outbox work (warning), rather than an invalid current inventory claim; cancelled or invalidated
boarding passes remain confirmed violations. Legacy purchases without a linked debit are reported separately as warnings requiring
review; the audit does not invent a debit or refund.

## Unresolved financial decision: refund headroom

Reproducible case (`test_refund_storage_headroom_is_atomic`):

1. A customer has 2,000,000.00 COP and buys a 150,000.00 COP ticket.
2. A valid simulated deposit of 999,998,149,999.99 COP fills the existing wallet to
   999,999,999,999.99 COP.
3. Refunding 150,000.00 COP would require 1,000,000,149,999.99 COP, outside the existing field.

The refund fails with a controlled error and the entire cancellation rolls back: ticket,
wallet and movement records remain unchanged. No refund is marked completed or truncated.
Approved funding can consume refund headroom; a business decision is still needed for
reserving that headroom or handling settlement when storage is exhausted. No new ceiling,
queue, external settlement service or wider money field was silently adopted.

## Verification and limits

Use the existing locked Python 3.13.16 environment and isolated PostgreSQL 17.7 cluster;
production databases and real email were not used. Fresh migrations and upgrade from the
reference schema were both exercised; only users.0011 is added. Test transport is in-memory.

Commands, from `backend/` with dedicated `TEST_DATABASE_URL` and test settings:

```bash
python -m pip check
ruff check .
ruff format --check .
python manage.py check
python manage.py migrate --noinput
python manage.py migrate --check
python manage.py makemigrations --check --dry-run
pytest --cov --cov-report=term-missing --cov-fail-under=70
python manage.py spectacular --validate --fail-on-warn --file /tmp/schema.yaml
python manage.py audit_integrity --json
```

Frontend: `npm ci`, `npm run build`. Production checks use synthetic settings for
`python manage.py check --deploy`; Render/Brevo configuration is preserved. Docker is
unavailable in this WSL environment. No remote CI, real email delivery or deployed acceptance
is claimed. Existing HSTS W005/W021 warnings and the frontend bundle-size advisory remain.

Browser artifacts: [ROOT/lifecycle script](../design/verification/final-integrity.cjs),
[results](../design/verification/final-integrity-results.json), and the existing
[chatbot A–J checks](../design/verification/chatbot.cjs). The browser server uses an isolated
synthetic database and temporary test settings trusting only the local Vite origin.

### Final execution results

| Verification | Actual result |
|---|---|
| Complete PostgreSQL regression | **718 passed, 0 failed**, 202.44 seconds |
| Coverage | **88.22%**; existing 70% threshold unchanged; tests/migrations excluded by repository configuration |
| Focused hardening checks | Earlier focused run: 247 passed; final strengthened lifecycle, concurrency, historical-work and corruption checks are included in the complete 718-test run |
| pip / Ruff / format / Django | Exit 0; 250 Python files formatted; no Django system-check errors |
| Fresh migration | All migrations including users.0011 applied on a dedicated fresh database |
| Upgrade migration | Reference-era populated test database upgraded through users.0011 successfully |
| Migration drift / pending migrations | Exit 0; no missing or ungenerated migrations |
| OpenAPI | `--validate --fail-on-warn` exit 0; management filters/status operation documented |
| Integrity command | Human-readable and JSON modes: **0 confirmed violations** on populated synthetic integration data |
| Deliberate corruption | Birth dates, legacy wallets, inventory, ticket class, debit attribution and pending PDFs detected; no automatic repair |
| Frontend | `npm ci` and production TypeScript/Vite build passed; existing bundle-size advisory remains |
| ROOT browser | 1440 px and 390 px: direct URL restrictions, navigation, detail/edit, confirmed deactivation/reactivation, own security, logout control and no chatbot; no page errors |
| Chatbot browser | Existing A–J scenarios and malformed/429/503/concurrent-submission fallbacks rerun successfully |
| Production | Synthetic Brevo/PostgreSQL settings pass deployment checks with intentional W005/W021 only |
| Docker | Unavailable in this WSL distribution; no container execution claimed |

Cross-domain evidence in `apps/sales/tests/test_final_integrity.py` includes ROOT's entire
registered-route matrix; create/operate/deactivate/reactivate lifecycle; reset/deactivation
serialization; route mutation races; real last-place reservation/purchase contention; actual
purchase versus OTP withdrawal; reprogrammed adult eligibility; atomic refund-headroom failure;
conflicting purchase/chatbot inputs; consistent audit snapshots and intentionally corrupted
records. Existing cumulative-delivery, cancellation-resolution, iteration03, withdrawal and
migration suites exercise the full registration/funding/booking/check-in sequence, round-trip
resolution, exact expiration, repeated cancellation/refund, guest scope and notification failure.

Early runs exposed old test payloads that relied on omitted cabins, silently ignored
purchase-only reservation fields, route upserts, or administrator wallets. Those fixtures
and assertions now reflect the explicitly superseding contracts while preserving their
rollback, idempotency and business assertions. Final review also reproduced and corrected
an audit false positive for legitimate delayed PDF delivery after flight completion.

The implementation is locally verified. Remaining decisions/checks are P-08 refund headroom,
separately authorized legacy-wallet cleanup, unavailable Docker, and unexecuted remote CI,
production-data audit, real email delivery and deployed acceptance.

## Follow-up acceptance review — 2026-12-06

The 718-test results above are the implementation checkpoint committed as `393b322`.
A subsequent user-requested review reproduced and closed four additional gaps:

- Unicode document normalization can expand the stored value (`ß` becomes `SS`). Both
  traveler APIs could accept the raw length and subsequently return HTTP 500. Normalized
  values are now checked against the actual model fields; traveler factories also validate
  before saving, and account model validation rechecks post-normalization bounds. Rejected
  requests return 400 and leave inventory, purchases, reservations and money unchanged.
- The administrator HTTP serializer restricted fields, but a direct call to the domain
  updater accepted technical privilege or email fields. The service now reuses the strict
  update contract and records denied mutations. Unsupported operation names cannot create
  invalid administration audit action values.
- A valid departure near Python's representational date limit could produce an unhandled
  arrival overflow. The shared calculator now returns controlled validation errors for
  unrepresentable dates without introducing a discretionary booking horizon.
- A delayed administrator-list response could overwrite results for newer search/status
  filters. Request generations now discard older responses; mutation-triggered reloads
  read the latest filters rather than stale closures.

The review additionally exercised a real, valid guest token: anonymous access resolves its
traveler ticket, while authenticated ROOT is denied through both HTTP and the domain adapter.
No new database migration, dependency, service or business ceiling is required for these fixes.

Final review verification:

| Check | Actual result |
|---|---|
| Complete isolated PostgreSQL regression | **727 passed, 0 failed**, 227.37 seconds |
| Coverage | **88.31%**, unchanged 70% minimum |
| Focused validation/integrity checks | 51 passed before the final full run, which also includes the unsupported-operation regression |
| pip, Ruff, formatting, Django, migrations, drift and OpenAPI | Exit 0 |
| Frontend | `npm ci` and production build pass; existing bundle-size advisory only |
| Browser | ROOT lifecycle at desktop/mobile, chatbot A–J, and deliberately reordered administrator search responses pass; no page errors |
| Integrity command | Zero confirmed violations on populated synthetic integration data |

Review tests are in `apps/sales/tests/test_final_review.py`. The browser race reproducer is
[final-review.cjs](../design/verification/final-review.cjs), with
[recorded results](../design/verification/final-review-results.json). The earlier implementation
records remain historical evidence. P-08 and the explicitly unexecuted environment/production
checks remain as documented above.


## Final Frontend–Backend Integration Review

Fecha: 2026-12-07. Base `f223e32`, trabajo exclusivo en `main`, árbol inicialmente limpio.
No se ejecutaron despliegues, push, operaciones sobre bases compartidas ni correo real.

| Fase | Resultado |
|---|---|
| 1 — Contratos | Detalle con ruta anidada, `creado_por` numérico, cancelación nullable; listado y detalle distinguidos; email ROOT nullable y tipo de tiquete de invitado sin precio pagado. |
| 2 — Búsqueda e itinerario | Apertura centralizada; regreso explícito conservado al reabrir; cambio de ida invalida regreso; generaciones para búsquedas, compatibilidad y catálogo; limpiar invalida respuestas y elimina parámetros URL. |
| 3 — Validaciones | Teléfonos ASCII de exactamente 10 dígitos, incluidos emergencia y administradores, conservando vacíos opcionales y ceros iniciales. Serializers no recortan espacios para aceptar formatos inválidos. Frontend alinea fechas/edades, nombres, controles, documentos normalizados, duplicados, catálogos, correo y longitudes; conserva errores específicos por pasajero. |
| 4 — Check-in y mensajería | Token leído antes de cargar; acceso invitado exclusivo y encabezado conservado; tickets anteriores descartados. Conversaciones con generaciones independientes, carga de detalle y respuesta vinculada al hilo capturado. Enlace de compras a `/mis-viajes`. |
| 5 — Política y verificación | Política profesional en español basada únicamente en Ley 1581 de 2012, contacto existente y consentimiento explícito. Reenvío desde perfil y enlace inválido; aviso de envío pendiente y actualización de sesión tras verificar. Compras/reservas exigen correo verificado antes de continuar. |
| 6 — Chatbot | Se conserva permiso centralizado para visitantes/CLIENTE y denegación de ADMINISTRADOR/ROOT; cliente añade guardia antes de solicitudes. Se conserva el descarte de respuestas al cambiar sesión/rol. |
| 7 — Reintentos | Claves por cuenta/tipo/huella SHA-256 en `sessionStorage`; importe aceptado de compra conservado sin recotizar un resultado incierto. No se guardan pasajeros, credenciales, tarjetas completas, CVV ni códigos OTP. Bloqueo de dobles envíos, cierre durante transacción y conversión durante confirmación; promesas resueltas al cancelar/desmontar. Rechazos definitivos y éxitos limpian metadatos; cambios incompatibles remiten al historial, sin replay automático. |
| 8 — Coherencia | Reembolso exige preview con versión; errores y estado vacío no se contradicen. Historial descarta respuestas antiguas y filtrar no reinicia el perfil. Se conservan CVV exclusivamente local, tarjetas de 16 dígitos sin Luhn, reglas financieras y aislamiento ROOT. Texto visible de componentes afectados sin etiquetas de simulación/desarrollo. |
| 9 — Verificación | Suite completa y verificaciones locales ejecutadas; auditorías y límites externos detallados abajo. No equivale a validación completa de CI/producción. |
| 10 — Entrega | Documentación actualizada y un único commit local con el mensaje solicitado; sin push. |

### Política y configuración

`current_registration_policy()` sigue siendo la autoridad central. Render configura
`LEY-1581-2012`, versión `1.0` y
`https://alas-web.onrender.com/api/v1/auth/registration-policy/document/`.
La ruta neutral reutiliza la vista documental; el alias histórico conserva su restricción
productiva. Configuración vacía, espacios sin contenido y URL inválida siguen bloqueando
registro. `ACADEMIC_DEMO_MODE` es interno, desactivado por defecto; Render lo habilita para
aceptación controlada, manteniendo `REGISTRATION_POLICY_APPROVED=false` y sin atribuir
aprobación legal externa. La bandera no se devuelve ni se muestra. Los valores locales de
política también usan referencia, versión y URL neutrales. Referencia legal:
[Ley Estatutaria 1581 de 2012](https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=49981).
Se conservaron las tres ramas `main`, despliegue automático desactivado, proxy/rewrites,
PostgreSQL, Brevo, secretos y Cron Job de Render; solo cambió configuración de política.

### Resultados realmente ejecutados

Entorno aislado: Python **3.13.16**, PostgreSQL **17.7**, configuración
`config.settings.test` y bases exclusivas `test_*`; no SQLite. Dependencias instaladas
con los hashes existentes. Playwright externo al producto, Chromium y Django/Vite locales;
correo en memoria, sin SMTP/Brevo real. Los scripts añadidos reutilizan el directorio de
verificación existente y no agregan dependencias al producto.

| Verificación | Resultado real |
|---|---|
| Suite completa final, `pytest --cov --cov-report=term-missing --cov-fail-under=70` | **795 aprobadas, 0 fallidas; cobertura 88,14 %** (355,60 s). Incluye compras/reservas únicas y completas, conversión, idempotencia, edades, teléfonos, política/consentimiento, correo persistido, check-in autenticado/invitado y restricciones por rol. |
| Configuración y registro tras ajustes | 133 aprobadas, 0 fallidas. |
| Contratos de teléfonos y vuelos | 55 aprobadas, 0 fallidas. Los subconjuntos se solapan con la suite completa; no se suman como casos distintos. |
| Ruff lint y formato | Correctos; 252 archivos Python comprobados. |
| Django, migraciones aplicadas y drift | `check`, `migrate --check` y `makemigrations --check --dry-run` correctos; sin nuevas migraciones. |
| OpenAPI | `spectacular --validate --fail-on-warn` correcto, sin advertencias. |
| Inicialización/tareas | Base vacía migrada; `initialize_runtime` dos veces y `run_background_tasks --once` correctos. Un intento previo sobre fixtures con IDs geográficos sintéticos colisionó con el catálogo completo; la comprobación válida se repitió sobre una base vacía independiente. |
| Frontend | `npm ci` y `npm run build` correctos; advertencia Vite de bundle mayor de 500 kB, sin error de compilación. |
| Dependencias instaladas Python | `pip check` correcto. |
| Auditoría Python producción | Sin vulnerabilidades conocidas en `requirements/production.txt`. |
| Auditoría Python desarrollo | **1 hallazgo**: `setuptools 84.0.0`, GHSA-xmj3-9gf7-h52w, corrección publicada 84.1.0. |
| Auditoría npm | **2 paquetes con severidad alta**, `react-router` y `react-router-dom` fijados en 7.18.4; avisos GHSA-2rq8-3rm6-2w8f y GHSA-qhgm-jj2j-75wj, corrección publicada 7.18.5. No se alteraron las versiones/locks existentes para ampliar el alcance. |

Navegador: acceso público, formulario de registro y documento vía proxy, formulario de
enlace invitado, login CLIENTE, cierre/reapertura de ida/regreso y creación real de reserva
`COMPLETO` con ambos IDs; enlace invitado abierto como CLIENTE emite exclusivamente
`X-Checkin-Token`; selección rápida de conversaciones; chatbot invisible y endpoints 403
para ADMINISTRADOR, login ROOT y rechazo de catálogo/chatbot. Sin excepciones de página.
También se comprobó edición administrativa real con ruta anidada y llegada recalculada;
reenvío del perfil con feedback 429, verificación real del token sintético con sesión
actualizada y reenvío neutral 202 desde enlace inválido.

Con respuestas interceptadas y retrasadas se ejecutaron: dos idas seleccionadas rápidamente,
limpieza durante búsqueda pendiente, detalles de conversación fuera de orden y reselección
del hilo actual con respuesta al destinatario correcto, compra interrumpida y reconstruida tras recarga sin
recotizar ni cambiar clave/importe, aislamiento entre cuentas y doble envío concurrente.
El módulo frontend se comprobó además con calendarios, edades, controles, nombres, documentos,
normalización/duplicados, teléfonos, correos y tamaño del grupo. Estas intercepciones acreditan
comportamiento del cliente; las transacciones reales y la concurrencia del servidor se
verificaron en la suite PostgreSQL.

### Límites conservados

- Docker no está disponible en esta distribución WSL: no se ejecutaron build/smoke de la
  imagen productiva ni `docker compose config`. PostgreSQL local es 17.7; el servicio CI
  declara 17.11. No se atribuye ejecución de GitHub Actions ni éxito al job externo #68.
- No se desplegó Render, no se comprobó el documento en el host remoto ni entrega real
  Brevo/SMTP. Se comprobó documento y proxy locales, política productiva controlada en tests
  y trabajo de correo persistido con entrega en memoria.
- No se recorrió manualmente cada pantalla de la lista extensa del encargo. Los recorridos
  de navegador anteriores son los efectivamente ejecutados; el resto de reglas/operaciones
  se verificó mediante la suite backend, sin equiparar esa evidencia a aceptación visual total.
- Las auditorías npm/desarrollo tienen los hallazgos heredados indicados; no son auditorías
  limpias. Se conservaron versiones y locks. P-08 financiero sigue fuera de este encargo.

### Archivos modificados

- `.env.example`
- `backend/apps/chatbot/responses.py`
- `backend/apps/flights/tests/test_cu01_programar_vuelo.py`
- `backend/apps/reference/catalogue.py`
- `backend/apps/sales/serializers.py`
- `backend/apps/sales/tests/test_booking_contract.py`
- `backend/apps/sales/tests/test_cancellation_resolution.py`
- `backend/apps/sales/tests/test_cumulative_delivery.py`
- `backend/apps/sales/tests/test_final_integrity.py`
- `backend/apps/sales/tests/test_iteration03.py`
- `backend/apps/users/administration_serializers.py`
- `backend/apps/users/errors.py`
- `backend/apps/users/policy.py`
- `backend/apps/users/serializers.py`
- `backend/apps/users/tests/test_administration.py`
- `backend/apps/users/tests/test_phone_contract.py`
- `backend/apps/users/tests/test_registration.py`
- `backend/apps/users/validators.py`
- `backend/apps/users/views.py`
- `backend/apps/wallets/serializers.py`
- `backend/config/settings/base.py`
- `backend/config/settings/development.py`
- `backend/config/urls.py`
- `docs/backend/FINAL_INTEGRITY_REVIEW.md`
- `docs/design/verification/README.md`
- `docs/design/verification/integration-flight-edit.cjs`
- `docs/design/verification/integration-messaging.cjs`
- `docs/design/verification/integration-races.cjs`
- `docs/design/verification/integration-retry.cjs`
- `docs/design/verification/integration-validation.cjs`
- `docs/design/verification/integration.cjs`
- `frontend/src/App.tsx`
- `frontend/src/bookingValidation.ts`
- `frontend/src/components/BookingModal.tsx`
- `frontend/src/components/ResendVerification.tsx`
- `frontend/src/components/SeatManager.tsx`
- `frontend/src/components/WalletPanel.tsx`
- `frontend/src/components/chatbot/ChatWidget.tsx`
- `frontend/src/home/HomeDemo.tsx`
- `frontend/src/operations.ts`
- `frontend/src/pages/AddCardPage.tsx`
- `frontend/src/pages/AdministratorsPage.tsx`
- `frontend/src/pages/CancellationsPage.tsx`
- `frontend/src/pages/CheckInPage.tsx`
- `frontend/src/pages/FlightsPage.tsx`
- `frontend/src/pages/MessagesPage.tsx`
- `frontend/src/pages/ProfilePage.tsx`
- `frontend/src/pages/RegisterPage.tsx`
- `frontend/src/pages/VerifyEmailPage.tsx`
- `frontend/src/types/flight.ts`
- `render.yaml`
