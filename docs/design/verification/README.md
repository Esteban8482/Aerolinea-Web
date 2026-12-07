# Verificación local del Hito 1

Ejecutar desde la raíz del repositorio con Django/worker/PostgreSQL de desarrollo y Vite
activos. Los scripts usan Playwright externo al producto; no se modificó `package.json` ni
el lockfile. En esta ejecución se instaló en `/tmp/alas-browser` y Chromium en el caché del
usuario. Las bibliotecas de Chromium que faltaban se extrajeron en `/tmp/alas-browser/libs`
sin instalar paquetes globales.

```bash
NODE_PATH=/tmp/alas-browser/node_modules \
LD_LIBRARY_PATH=/tmp/alas-browser/libs/extracted/usr/lib/x86_64-linux-gnu \
node docs/design/verification/visual.cjs
```

Usar el mismo entorno para `selectors.cjs`, `states.cjs`, `session-race.cjs` y `dialog.cjs`.
En otro equipo adaptar las rutas a su instalación local de Playwright. Ejecutar los scripts
secuencialmente para reducir consumo y evitar competencia por foco. Los scripts de sesión y
diálogo leen las credenciales **ficticias de desarrollo** ya publicadas en README; no usarlos
contra un entorno compartido o de producción. No cambian contraseñas ni confirman compras,
cancelaciones o modificaciones de datos de negocio.

- `visual.cjs`: login, recuperación, verificación sin token y restablecimiento con token
  sintético, en 1440×1000, 768×1024 y 390×844. Captura implementación, overflow y labels.
- `selectors.cjs`: geografía real, dependencias, teclado, paginación y escenarios de red
  simulados (503, vacío y respuestas fuera de orden). No cambia catálogos.
- `states.cjs`: éxito de verificación/reset **simulado en navegador**, validación de
  confirmación, recuperación real de una cuenta inexistente `.invalid`, selector comercial
  real y revisión móvil de consumidores. No envía correo a una cuenta real.
- `session-race.cjs`: login/recarga/logout reales de CLIENTE y ADMINISTRADOR; retiene una
  respuesta autenticada anterior al logout y la libera después para verificar que se ignora.
- `dialog.cjs`: administrador abre confirmación y sale con Escape; verifica ciclo y retorno
  de foco. No envía la cancelación.

Las capturas están en `../implementation-screenshots/`. Los estados simulados acreditan la
interfaz; los tests Django sobre base aislada acreditan los contratos y reglas del servidor.
El checkpoint principal registra resultados, entorno y límites; estos scripts no equivalen
a CI, entrega SMTP, evaluación completa WCAG ni aceptación de hitos posteriores.

## HU-021

`chatbot.cjs` exercises scenarios A–J against a dedicated synthetic HU-021 server, including
real API/CSRF requests, same-page query hydration, role transitions, 503 fallback and widths
1440/768/390. It requires the fixture accounts explicitly identified in that script and must
only target the isolated database. [Results](chatbot-results.json) and
[backend evidence](../../backend/HU-021.md) distinguish local checks from deployment evidence.
No frontend test framework or product dependency was added.

## Final Frontend–Backend Integration Review

Los scripts `integration.cjs`, `integration-races.cjs`, `integration-retry.cjs` e
`integration-validation.cjs` reutilizan
Playwright externo y la aplicación en `127.0.0.1:5173`; ejecutarlos secuencialmente con el
mismo `NODE_PATH`/`LD_LIBRARY_PATH` del entorno disponible. No agregan dependencias al producto.
`integration.cjs` **crea reservas y conversaciones**: requiere una base local aislada,
las cuentas sintéticas de `seed_dev_data`, perfiles completos, geografía enlazada y los vuelos
XX0001/XX0002 futuros. Nunca ejecutarlo contra datos compartidos. Los scripts de carreras y reintentos
interceptan las respuestas de búsqueda y operaciones financieras para comprobar carreras,
reintentos, doble envío y recuperación de metadatos tras recargar; no ejecutan pagos reales.
`integration-validation.cjs` comprueba las reglas del módulo frontend con fechas y datos
sintéticos. Los resultados y límites de esta ejecución constan en el informe de integridad del backend.

`integration-flight-edit.cjs` usa la misma cuenta administrativa y **modifica XX0003** en
la base sintética aislada para comprobar la ruta anidada y la llegada recalculada; tampoco
se ejecuta contra un entorno compartido.

`integration-messaging.cjs` crea dos conversaciones sintéticas y una respuesta; retiene
respuestas de detalle para comprobar cambios rápidos, reselección del hilo actual y
el destinatario de la respuesta. Usar exclusivamente la base aislada y la cuenta CLIENTE.
