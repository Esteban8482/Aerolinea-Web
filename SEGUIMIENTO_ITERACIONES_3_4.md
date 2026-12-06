# Seguimiento de historias — Iteraciones 3 y 4

Actualizado: 2026-12-06

Este registro sigue el trabajo autorizado historia por historia, conforme a
`GUIA_MAESTRA_ITERACIONES_3_4.md`. La existencia de una implementación o de pruebas en el
repositorio no se considera por sí sola evidencia de integración actual con el backend real.

## Estado general

- Auditoría inicial completada. Se inspeccionaron arquitectura, servicios y contratos backend,
  pantallas y llamadas frontend, pruebas existentes y documentación de iteraciones.
- La carpeta de trabajo original no contenía `.git`; por ello no se pudieron comprobar rama,
  estado del worktree ni cambios locales previos al inicio. No se modificó el backend.
- La matriz registra como **PARCIAL** las historias con evidencia de implementación pero sin
  verificación integral reciente frontend/backend. **DEFECTUOSA** identifica una discrepancia
  funcional confirmada; no implica que todo el resto de esa historia esté ausente.
- Se atendieron, una por una, las seis historias del bloque de Iteración 3
  (HU-002/003/004/014/016/017). En Iteración 4 se cotejaron HU-011, HU-015 y HU-019 sin
  reconstruir sus flujos; HU-018 y HU-020 recibieron ajustes frontend acotados, y HU-021 está en
  verificación de navegación.
- Las historias de Iteración 3 siguen **PARCIALES** hasta ejecutar sus pruebas backend y verificar
  los recorridos con el backend real; el entorno local no permite esas verificaciones.

## Matriz de seguimiento

| Orden | Historia | Estado | Evidencia actual | Pendiente |
|---:|---|---|---|---|
| 1 | HU-002 — Edición de vuelo programado | **PARCIAL** | `PATCH /api/v1/flights/{id}/`; lógica de edición, recálculo de llegada y notificación backend; formulario de administración frontend. Cambio frontend registrado abajo. Pruebas existentes en `backend/apps/flights/tests/test_cu02_editar_vuelo.py` y `test_hu001_002_003_acceptance.py`. | Ejecutar pruebas backend disponibles y validar flujo contra backend real, incluyendo fechas en zona del origen y respuesta con llegada recalculada. |
| 2 | HU-003 — Cancelación de vuelo | **PARCIAL** | Cancelación administrativa y gestión del comprador implementadas; el comprador puede elegir reubicación o reembolso en `/cancelaciones`. Pruebas de resolución existentes. Se corrigió la presentación de horarios de alternativas a hora local del origen/destino. | Ejecutar pruebas backend e integración real; ambas están bloqueadas por el entorno descrito para HU-002. |
| 3 | HU-004 — Promociones de vuelos | **PARCIAL** | Formulario administrativo por vuelo/clase, publicación de noticias y precio vigente en búsqueda/cotización existentes. Ajuste de etiqueta de precio en noticias para distinguir clase. Pruebas API/reglas en `backend/apps/sales/tests/test_iteration03.py`. | Ejecutar pruebas backend e integración real, incluyendo notificaciones a suscriptores y cotización/compra dentro de la vigencia. |
| 4 | HU-014 — Cancelación de compra/reserva | **PARCIAL** | Modal de historial llama los endpoints reales de compra/reserva; API calcula `can_cancel` con ventanas y reembolso por tiquete. Pruebas existentes de reembolso, ventana vencida y reintento seguro. | Ejecutar pruebas backend e integración real, bloqueadas por el entorno descrito para HU-002. |
| 5 | HU-016 — Check-in y pase de abordar | **PARCIAL** | UI consulta y confirma grupos, descarga PDF y soporta acceso por sesión o enlace de viajero; API y pruebas existentes. Corregida la presentación de salida a hora local del origen. | Ejecutar pruebas backend e integración real de check-in, correo y PDF; bloqueadas por el entorno descrito para HU-002. |
| 6 | HU-017 — Cambio de silla | **PARCIAL** | Mapa gráfico de cabina llama al mapa/API de cambio existente; interfaz bloquea silla ocupada/de otra clase, cambio repetido y cambios tras check-in. Pruebas backend cubren reglas y concurrencia. | Ejecutar pruebas backend e integración real, bloqueadas por el entorno descrito para HU-002. |
| 7 | HU-011 — Retiro de billetera con segundo factor | **PARCIAL** | `WalletPanel` solicita OTP de seis dígitos, confirma destino/monto y manda `Idempotency-Key`; actividad muestra retiro, fecha, medio enmascarado, monto y saldo resultante. API/outbox y casos backend existentes. | Ejecutar pruebas backend e integración real de email y retiro; pruebas integrales planificadas para mañana. |
| 8 | HU-015 — Historial unificado | **PARCIAL** | `ProfilePage` envía filtros de categoría/estado/fechas/vuelo; muestra compra/reserva, viajeros, silla, check-in, precio y acciones según banderas API. Pruebas de filtros y propiedad existentes. | Ejecutar pruebas backend e integración real de filtros/acciones; pruebas integrales planificadas para mañana. |
| 9 | HU-018 — Noticias y promociones | **PARCIAL** | `NewsPage` consulta el endpoint real y presenta vuelos, promociones, detalle y acceso a reserva/compra; `ProfilePage` permite suscribirse o cancelar. Errores de carga/suscripción visibles, sin estado vacío engañoso. | Ejecutar pruebas backend y verificar publicaciones, suscripción y contenido visible con datos backend actuales. |
| 10 | HU-019 — Mensajería con administradores | **PARCIAL** | `MessagesPage` permite crear/listar hilos, consultar el historial y responder por rol; el endpoint aplica sesión y propiedad; respuesta administrativa crea aviso persistente. | Ejecutar pruebas backend e integración desplegable, incluida entrega/procesamiento de notificaciones. |
| 11 | HU-020 — Recomendaciones de vuelos | **PARCIAL** | `/recomendaciones` consume `/api/v1/flights/recommendations/`, muestra ruta/fecha/hora/costo y permite avanzar a compra; backend aplica cliente autenticado, historial/fallback y exclusión de vuelos no vigentes. Home y pantalla presentan errores sin confundirlos con lista vacía. | Ejecutar pruebas backend e integración desde sesión real de cliente; validar historial, fallback y retiros de vuelos. |
| 12 | HU-021 — Asistente de soporte | **PARCIAL** | El destino permitido `destinations` usa `/catalogo`; ahora `App` renderiza allí la vista existente de vuelos, que incluye el catálogo público por ciudad. La compilación y una prueba de ruta con backend desconectado pasaron. | Probar navegación del chatbot con backend activo y validar criterios/alternativas en los flujos reales. |

## HU-002 — Edición de vuelo programado

### Cotejo y diagnóstico

Se cotejaron los criterios de HU-002 en la página 3 del PDF original
`docs/Historias_Usuario_Sistema_Tiquetes_Aereos.pdf` y en la versión actualizada
`docs/Historias_Usuario_Sistema_Tiquetes_Aereos_Actualizadas.pdf`. Ambos requieren edición
administrativa de un vuelo programado, conservar inmutables código/ruta/tipo, recalcular la
llegada, avisar a clientes con reservas o compras vigentes y rechazar una nueva salida pasada.

El backend ya expone el detalle y el `PATCH /api/v1/flights/{id}/`, aplica las reglas de edición,
calcula la llegada según ruta/zona horaria y produce las notificaciones. El frontend ya tenía
los campos editables e inmutables; faltaban una validación preventiva de salida pasada en la
zona horaria del origen y mostrar en el éxito la llegada calculada por el backend. El servicio
backend continúa siendo la autoridad de validación.

### Cambio frontend

En `frontend/src/pages/FlightsPage.tsx`:

- Se compara la fecha/hora propuesta con el momento actual en la zona horaria IANA del origen,
  tanto antes de continuar como al enviar el formulario.
- Los campos de fecha y hora exponen sus límites mínimos correspondientes.
- El mensaje de éxito presenta fecha y hora de llegada recibidas en la respuesta del `PATCH`;
  el frontend no intenta recalcularlas.

### Verificación y límites

- `npm ci` en `frontend/`: completó; npm reportó dos vulnerabilidades altas. No se aplicaron
  actualizaciones automáticas.
- `npm run build` en `frontend/`: completó correctamente; TypeScript y Vite compilaron. Vite
  avisó que el chunk JavaScript principal supera el umbral recomendado de 500 kB.
- El backend cuenta con casos para edición, fecha pasada, estado, permisos, campos inmutables,
  recálculo y notificaciones (`backend/apps/flights/tests/test_cu02_editar_vuelo.py` y
  `backend/apps/flights/tests/test_hu001_002_003_acceptance.py`), pero no pudieron ejecutarse:
  el Python disponible no tiene Django instalado. No se instalaron dependencias del backend.
- `docker compose ps` tampoco pudo cargar la configuración: faltan `DJANGO_SECRET_KEY` y
  `POSTGRES_PASSWORD` requeridos por el `.env`; además, el Docker Engine no está disponible. No se
  generaron secretos ni se creó ese archivo.
- No se ejecutó una prueba de integración frontend/backend ni se confirmó un backend activo.
  Por tanto, HU-002 no se declara completa.

### Archivos

- Modificado: `frontend/src/pages/FlightsPage.tsx`.
- Creado: `SEGUIMIENTO_ITERACIONES_3_4.md`.
- Backend: sin modificaciones.

## HU-003 — Cancelación de vuelo programado

### Cotejo y diagnóstico

Se cotejaron las páginas de HU-003 del PDF original y el actualizado. Los criterios coinciden:
cancelar un vuelo programado con motivo, dejarlo fuera de búsqueda/reserva/compra, notificar a
los afectados, ofrecer reembolso o reubicación y revertir la cancelación si falla un reembolso.

El backend implementa el flujo transaccional actual como una resolución por comprador:
libera reservas no pagadas, conserva el vuelo cancelado en el historial, crea una resolución
pendiente por compra afectada y notifica el enlace de gestión. El comprador confirma reubicación
del grupo completo o reembolso desde `/cancelaciones`; el backend comprueba alternativas,
acredita los importes y protege la resolución ante conflictos/reintentos. Esto evita que el
frontend prometa un reembolso automático al administrador.

El frontend ya disponía de la confirmación administrativa, la lista/detalle de resoluciones,
el resumen de reembolso, la selección de alternativas, y los endpoints correspondientes. La
revisión detectó que las horas de alternativas y de reubicaciones confirmadas se mostraban
convirtiendo timestamps UTC a la zona horaria del navegador. Se cambió a los campos locales de
salida y llegada que entrega `VueloListSerializer`, etiquetándolos como hora local de origen y
destino para evitar mostrar una hora distinta a la programada.

### Verificación y límites

- Pruebas backend existentes en `backend/apps/sales/tests/test_cancellation_resolution.py`
  cubren notificación, resolución pendiente, reubicación de grupo, capacidad, reembolso,
  trayectos de ida y vuelta, autorización, conflictos, rollback y reintentos. No se pudieron
  ejecutar: aplica el mismo bloqueo de Django y configuración Compose registrado para HU-002.
- No se ha ejecutado flujo de extremo a extremo con email/backend activo. HU-003 permanece
  **PARCIAL**; la evidencia de implementación no equivale a integración verificada.

### Archivos

- Modificado: `frontend/src/pages/CancellationsPage.tsx`.
- Backend: sin modificaciones.

## HU-004 — Creación de promoción sobre un vuelo

### Cotejo y diagnóstico

Se cotejaron las páginas de HU-004 del PDF original y el actualizado. Coinciden en los
criterios: precio positivo menor que la tarifa vigente, fin de vigencia no posterior a la
salida, precio promocional para cupos disponibles en búsqueda/carrito, noticia generada y
rechazo si el vuelo no tiene cupos o ya fue realizado/cancelado.

El backend cuenta con `POST/GET /api/v1/sales/flights/{id}/promotions/`, valida estado,
fecha/hora, clase, tarifa, cupos disponibles y periodos superpuestos; crea la noticia de la
promoción y el mecanismo de notificación. La API de vuelos y la cotización exponen el precio
vigente por clase. El frontend ya tenía el formulario administrativo con clase, precio,
periodo inmediato o programado; también muestra precios actuales en resultados y cotización.

En noticias, el precio de una promoción de primera clase se presentaba bajo la etiqueta
genérica «Desde por persona», que podía confundirse con la tarifa económica más baja. Se
ajustó la etiqueta para identificar precio promocional y clase; las noticias no promocionales
conservan «Desde por persona».

### Verificación y límites

- `backend/apps/sales/tests/test_iteration03.py` incluye validaciones de promociones y prueba
  de API/visibilidad de noticias; no pudo ejecutarse por la falta de Django y la configuración
  Compose requerida, como se registró para HU-002.
- `npm run build` en `frontend/`: pasó después de los cambios de HU-003 y HU-004. Se mantiene
  el aviso de Vite por el chunk principal de 521.54 kB.
- No se verificaron notificaciones reales, compra contra backend ni vigencia con un servidor
  activo. HU-004 permanece **PARCIAL**.

### Archivos

- Modificado: `frontend/src/pages/NewsPage.tsx`.
- Backend: sin modificaciones.

## HU-014 — Cancelación de reserva o compra

### Cotejo y diagnóstico

Se cotejaron las páginas de HU-014 del PDF original y el actualizado. Los criterios coinciden:
cancelar una reserva vigente o compra confirmada dentro del plazo, devolver cupos/sillas,
acreditar el valor pagado a la billetera como reembolso y conservar la operación en el historial.
El límite documentado es una hora antes para vuelos nacionales y tres horas antes para vuelos
internacionales.

El historial frontend muestra la acción según `can_cancel` devuelto por la API y confirma
separadamente cancelar la compra o liberar la reserva. Usa `POST /api/v1/sales/purchases/{id}/cancel/`
y `POST /api/v1/sales/reservations/{id}/cancel/`; ante éxito recarga el historial y presenta
el resultado. El backend verifica elegibilidad/ventana, registra los reembolsos por tiquete y
libera inventario de forma transaccional. No encontré discrepancia de contrato que justifique
reconstruir el flujo.

### Verificación y límites

- `backend/apps/sales/tests/test_cu14_cancelar_reserva_compra.py` cubre compra/reembolso,
  liberación de silla, rechazo fuera de ventana nacional e internacional y reintento sin doble
  reembolso. No pudo ejecutarse por el bloqueo de Django/Compose indicado para HU-002.
- No se verificó contra sesión, historial ni billetera de un backend activo. HU-014 permanece
  **PARCIAL**.

### Archivos

- Sin cambios de código en HU-014.
- Backend: sin modificaciones.

## HU-016 — Check-in y emisión del pasabordo

### Cotejo y diagnóstico

Se cotejaron las páginas de HU-016 del PDF original y el actualizado. Los criterios coinciden:
check-in disponible solo durante las 24 horas previas a la salida, silla bloqueada después de
confirmar, pasabordo PDF generado/enviado y posibilidad de gestionar juntos los tiquetes de
una compra.

La pantalla existente consulta tiquetes autorizados por sesión de comprador o por enlace de
viajero, agrupa por compra/vuelo, permite seleccionar varios pasajeros para una única llamada
de check-in y ofrece la descarga privada del PDF. El flujo de enlace envía el token por
`X-Checkin-Token`, extrae el secreto del fragmento y limpia la URL; el backend conserva las
validaciones temporales y de grupo. El componente de silla impide cambiarla después de
confirmar check-in.

La revisión encontró que el horario mostrado para seleccionar el vuelo y en el detalle se
convertía de UTC a la zona del navegador, aunque la API también entrega los campos locales del
origen. Se ajustó la pantalla para mostrar fecha y hora locales del vuelo, explícitamente
etiquetadas como hora local del origen.

### Verificación y límites

- La suite `backend/apps/sales/tests/test_iteration03.py` cubre confirmación y PDF; `test_cumulative_delivery.py`
  cubre recorrido de comprador y enlace de viajero, token, PDF y notificación. No pudieron
  ejecutarse por falta de Django y configuración Compose.
- `npm run build` en `frontend/` pasó tras este cambio y los cambios previos de Iteración 3;
  se mantiene el aviso de Vite sobre el tamaño del chunk principal.
- No se verificaron worker de correo, entrega del PDF ni integración con backend activo.
  HU-016 permanece **PARCIAL**.

### Archivos

- Modificado: `frontend/src/pages/CheckInPage.tsx`.
- Backend: sin modificaciones.

## HU-017 — Cambio de la silla asignada

### Cotejo y diagnóstico

Se cotejaron las páginas de HU-017 del PDF original y el actualizado. Los criterios coinciden:
un cambio voluntario por tiquete, antes de confirmar el check-in, solo a una silla disponible
de la clase adquirida; se incrementa el contador tras confirmación y se rechaza una silla
ocupada o de otra clase. La reserva transaccional evita asignación simultánea duplicada.

El componente existente `CabinSeatMap` presenta cabina y estados; deshabilita sillas ocupadas,
reservadas, de otra clase y la silla actual. `SeatManager` impide abrir el cambio tras check-in,
después de usar el cambio permitido o tras la salida; confirma la selección y llama al endpoint
de comprador o al endpoint restringido por token de viajero. El backend vuelve a validar
propiedad, clase, disponibilidad, límite y estado de check-in bajo bloqueo de inventario.
No se encontró una discrepancia frontend/backend que justifique cambiar este flujo.

### Verificación y límites

- `backend/apps/sales/tests/test_cu17_cambiar_silla.py` contiene casos de éxito, segundo cambio,
  clase incorrecta y check-in confirmado. No pudo ejecutarse por falta de Django y configuración
  Compose. La transacción de inventario serializa la mutación, pero no se reporta una prueba de
  concurrencia específica de HU-017.
- La compilación frontend pasó tras los cambios de HU-003, HU-004 y HU-016; HU-017 no requirió
  cambios de código.
- No se ha comprobado el mapa ni el cambio de silla contra un backend activo. HU-017 permanece
  **PARCIAL**.

### Archivos

- Sin cambios de código en HU-017.
- Backend: sin modificaciones.

## HU-011 — Retiro de billetera con segundo factor

### Cotejo y diagnóstico

Se cotejaron las páginas de HU-011 del PDF original y el actualizado. Coinciden en los
criterios: rechazar retiros superiores al saldo, exigir segundo factor por correo antes del
débito, registrar fecha/tipo/medio/importe/saldo y bloquear códigos incorrectos o vencidos.

`WalletPanel` ya presenta métodos registrados disponibles, valida importe mínimo y saldo antes
de pedir autorización, muestra el destino enmascarado, solicita el código de seis dígitos y
exige confirmación explícita. La ejecución usa `POST /api/v1/sales/wallet/withdraw/` con
`Idempotency-Key`; la actividad refleja tipo, fecha, método enmascarado, importe y saldo
resultante. El contrato de backend también vuelve a verificar saldo, vigencia y coincidencia
del código/desafío antes de debitar. No encontré una discrepancia frontend/backend que requiera
cambios de código.

### Verificación y límites

- `backend/apps/wallets/tests/test_withdrawals.py` cubre retiro exitoso/outbox, saldo insuficiente
  al pedir y confirmar, código incorrecto/vencido, medio inactivo y concurrencia retiro-compra.
  Las pruebas no se ejecutaron en este entorno; el usuario indicó que las pruebas pertinentes
  se realizarán mañana.
- No se ha probado entrega real del correo ni retiro contra backend activo. HU-011 permanece
  **PARCIAL** hasta esa verificación.

### Archivos

- Sin cambios de código en HU-011.
- Backend: sin modificaciones.

## HU-015 — Historial de reservas, compras y cancelaciones

### Cotejo y diagnóstico

Se cotejaron las páginas de HU-015 del PDF original y el actualizado. Coinciden en los
criterios de listar operaciones ordenadas por fecha, filtrar por estado/fecha/vuelo, mostrar
detalle con silla/códigos/check-in, habilitar acciones según estado/plazos y denegar detalles
ajenos.

`ProfilePage` envía los filtros `categoria`, `estado`, `fecha_desde`, `fecha_hasta` y `vuelo`
al endpoint real `GET /api/v1/sales/history/`. El resultado incluye compras y reservas con
vuelos, pasajeros, códigos, precios, estado, sillas y banderas calculadas para comprar,
cancelar, check-in, cambio de silla y descarga del PDF; la UI condiciona las acciones a esas
banderas. El backend filtra recursos por el cliente autenticado y valida propiedad en el
detalle. No encontré una discrepancia de contrato que requiera cambios de código.

### Verificación y límites

- `backend/apps/sales/tests/test_hu015_history.py` cubre listado ordenado, filtros,
  vencimiento/liberación de reserva, estado de check-in y rechazo de acceso a recursos ajenos.
  Las pruebas quedan para la sesión de pruebas indicada para mañana.
- No se ha validado con datos del backend activo. HU-015 permanece **PARCIAL**.

### Archivos

- Sin cambios de código en HU-015.
- Backend: sin modificaciones.

## HU-018 — Gestión de noticias y promociones

### Cotejo y diagnóstico

Se cotejaron las páginas 25 de los PDF original y actualizado. Los criterios coinciden:
registrar la suscripción y la baja desde el perfil; mostrar noticias de vuelos programados y
promociones vigentes; presentar el vuelo asociado y facilitar continuar a reserva/compra; y
mostrar un estado vacío explícito. Ambos documentos indican que vuelos cancelados o realizados
se retiran y que la baja puede hacerse en cualquier momento. La asignación de iteración sí
difiere (Iteración 5 en el PDF original, Iteración 4 en el actualizado); se sigue la guía y la
fuente actualizada para este trabajo.

El backend expone `GET /api/v1/sales/flight-news/`, filtra vuelos programados con salida futura
y promociones vigentes, y pagina los resultados. El perfil expone `GET/PATCH
/api/v1/auth/profile/` y persiste el estado de suscripción. `NewsPage` muestra la ruta, horario,
contenido y precio/clase promocional, además del acceso a reserva/compra; `ProfilePage` ya ofrece
suscripción y cancelación. No se encontró discrepancia de endpoint o estructura que requiriera
cambios backend.

### Cambios frontend

- En `frontend/src/pages/HomePage.tsx`, los errores al cargar noticias destacadas ahora se
  presentan como alerta, en vez de ocultar silenciosamente la sección.
- En `frontend/src/pages/NewsPage.tsx`, los errores al consultar o actualizar la suscripción
  ahora se muestran como alerta de error; antes la consulta se silenciaba y el fallo de
  actualización se presentaba con estilo de éxito. Se evita además actualizar el estado tras
  desmontar la página.

### Verificación y límites

- `npm run build` en `frontend/`: completó correctamente; TypeScript y Vite compilaron. Vite
  conserva la advertencia del chunk JavaScript principal superior a 500 kB.
- `backend/apps/communications/tests/test_hu018_hu019_news_and_messaging.py` cubre estado vacío,
  noticias/promociones y retiro de contenido al cancelar o realizar vuelos.
  `backend/apps/users/tests/test_profile_and_subscription.py` cubre suscripción y baja. Las
  pruebas backend quedan para la sesión de pruebas indicada para mañana.
- No se verificó contra un backend activo. HU-018 permanece **PARCIAL**.

### Archivos

- Modificados: `frontend/src/pages/HomePage.tsx`, `frontend/src/pages/NewsPage.tsx` y
  `SEGUIMIENTO_ITERACIONES_3_4.md`.
- Backend: sin modificaciones.

## HU-019 — Mensajería con administradores

### Cotejo y diagnóstico

Se cotejaron las páginas 26 de los PDF original y actualizado. Coinciden en los criterios:
el usuario autenticado envía mensajes en un hilo; el sistema conserva mensajes y fechas; avisa
al usuario cuando responde un administrador; y los visitantes no autenticados no pueden enviar.
La asignación de iteración difiere (Iteración 5 en el PDF original, Iteración 4 en el
actualizado); se sigue la guía y la fuente actualizada.

`MessagesPage` cubre cliente y administrador en `/mensajes`: lista hilos, ofrece filtro de
estado y contadores de nuevos mensajes, muestra mensajes con remitente/fecha y permite enviar
o responder. Los visitantes reciben la vista de autenticación requerida. El backend usa
`/api/v1/communications/conversations/`, sus rutas de detalle y mensajes, exige sesión y limita
los hilos del cliente a su propietario. La respuesta del administrador registra un aviso
persistente para correo según DEC-13. El endpoint, los datos consumidos y el flujo de permisos
son coherentes; no encontré una discrepancia que requiera cambios de código.

### Verificación y límites

- `backend/apps/communications/tests/test_hu018_hu019_news_and_messaging.py` cubre bloqueo de
visitantes, creación, aislamiento entre clientes, respuesta administrativa, conservación y
orden temporal del hilo y notificación/outbox.
- Las pruebas backend no se ejecutaron; la comprobación de integración y el procesamiento/
entrega de correo quedan para la sesión de pruebas indicada para mañana.
- Sin cambios de código en HU-019. Permanece **PARCIAL** hasta esa verificación.

### Archivos

- Sin cambios de código en HU-019.
- Backend: sin modificaciones.

## HU-020 — Consulta de recomendaciones de vuelos

### Cotejo y diagnóstico

Se cotejaron las páginas 27 de los PDF original y actualizado. Coinciden en los criterios:
recomendaciones solo para clientes autenticados; cada resultado muestra origen, destino, fecha,
hora y costo por persona; vuelos cancelados o realizados se retiran; y visitantes,
administradores y ROOT no acceden al panel. Ambos indican que, sin historial, se muestran vuelos
y promociones recientes y que las recomendaciones se actualizan con nuevas búsquedas. La
asignación difiere (Iteración 5 en el PDF original, Iteración 4 en el actualizado); se sigue la
guía y la fuente actualizada.

El endpoint real `GET /api/v1/flights/recommendations/` aplica `IsAuthenticated` e `IsClient`.
`build_recommendations` utiliza búsquedas y compras recientes, devuelve vuelos futuros
programados con rutas activas y cupos disponibles, prioriza el historial y ofrece vuelos y
promociones recientes como fallback sin historial. La página `/recomendaciones` presenta los
campos requeridos y permite avanzar a reserva/compra; `HomePage` también presenta una selección
destacada. Las vistas frontend reflejan el acceso por rol.

### Cambios frontend

- En `frontend/src/pages/RecommendationsPage.tsx`, si falla la API se conserva el aviso de error
  sin mostrar además un mensaje de «no hay vuelos», que habría confundido el fallo con una
  respuesta vacía válida.
- En `frontend/src/pages/HomePage.tsx`, los errores al cargar recomendaciones ya no se ocultan.
- En `frontend/src/pages/NewsPage.tsx`, se evita el mismo estado vacío engañoso ante error de
  carga, manteniendo separadas las respuestas vacías y los fallos de API (ajuste asociado a
  HU-018).

### Verificación y límites

- `backend/apps/flights/tests/test_hu020_recommendations.py` cubre acceso por rol, fallback sin
  historial, actualización tras búsqueda/compra y retiro tras cancelación/realización. No se
  ejecutó en este entorno; queda para la sesión de pruebas indicada para mañana.
- `npm run build` en `frontend/`: completó correctamente; TypeScript y Vite compilaron. Vite
  conserva la advertencia del chunk JavaScript principal superior a 500 kB.
- No se verificó con sesión cliente ni backend activo. HU-020 permanece **PARCIAL**.

### Archivos

- Modificados: `frontend/src/pages/HomePage.tsx`, `frontend/src/pages/NewsPage.tsx`,
  `frontend/src/pages/RecommendationsPage.tsx` y `SEGUIMIENTO_ITERACIONES_3_4.md`.
- Backend: sin modificaciones.

## HU-021 — Uso del chatbot de apoyo

### Cotejo y diagnóstico

Se cotejaron las páginas 28 de los PDF original y actualizado. Los criterios coinciden:
disponibilidad para visitante/cliente; navegación a la vista adecuada; no ejecución de
reservas, compras, cancelaciones ni retiros desde el chatbot; y alternativa de búsqueda y
mensajería cuando el servicio no está disponible. La asignación difiere (Iteración 6 en el PDF
original, Iteración 4 en el actualizado); se sigue la guía y la fuente actualizada.

El widget y el mapeo de destinos están implementados. Encontré que `navigation.ts` dirige la
acción `destinations` a `/catalogo`, pero `App.tsx` redirigía ese path a `/vuelos`. La vista
existente `FlightsPage` ya integra búsqueda pública, lista de vuelos y catálogo por ciudad; por
ello cambié únicamente la ruta para renderizar ese componente directamente en `/catalogo`, sin
crear una pantalla o API paralela.

### Cambio frontend

- En `frontend/src/App.tsx`, `/catalogo` renderiza `FlightsPage` y conserva `/catalogo` como
  destino final de la acción `destinations`.

### Verificación y límites

- `npm run build` en `frontend/`: completó correctamente; TypeScript y Vite compilaron. Vite
  conserva la advertencia del chunk JavaScript principal superior a 500 kB.
- Prueba smoke en navegador: `/catalogo` mantuvo la ruta y renderizó la vista de vuelos con el
  selector «Ciudad del catálogo». El backend no estaba disponible y respondió 502 a las llamadas
  de datos; esto no acredita integración ni navegación emitida por el chatbot.
- `docs/backend/HU-021.md` registra pruebas previas de backend y navegador; no se repitieron en
  este entorno. Se dejan las pruebas integrales para mañana. HU-021 permanece **PARCIAL**.

### Archivos

- Modificados: `frontend/src/App.tsx` y `SEGUIMIENTO_ITERACIONES_3_4.md`.
- Backend: sin modificaciones.

## Cierre del bloque de Iteración 3

Se revisaron las seis historias en el orden de seguimiento y se conservaron los contratos
backend existentes. Los ajustes frontend del pase fueron la validación/feedback de HU-002, la
hora local en reubicaciones HU-003 y check-in HU-016, y la etiqueta de precio por clase en
noticias HU-004. HU-014 y HU-017 no necesitaron cambios de código tras el cotejo.

`npm run build` terminó correctamente después de los cambios; Vite conserva la advertencia del
chunk principal superior a 500 kB. La Iteración 3 queda pendiente de pruebas backend e
integración: Python no tiene Django, Compose requiere configuración local privada y Docker Engine
no está disponible. La Iteración 4 continúa historia por historia y las historias revisadas
siguen parciales hasta completar la verificación indicada. Ninguna historia se marca completa
sin esa evidencia.
