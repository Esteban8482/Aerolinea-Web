# Informe de aceptación funcional

## Actualización posterior — cabinas e identidad de sillas

Cabina nacional **150 (25/125)** con primera 2-2 y económica 3-3; internacional **250 (50/200)** con primera 2-2-2 y económica 3-3-3. Identidad única calculada en backend, campo aditivo readOnly `codigo_silla`, reutilizado en mapa, confirmación, historial, check-in y PDF. Sin renumeración ni migraciones; se preservan los cambios previos del pasabordo y acceso invitado.

**24 escenarios focalizados PASS; 85 pruebas backend PASS; Ruff, build y OpenAPI PASS.** Cambios reales 8B, 10A y 8C; PDF y adjunto de primera con 3F comprobados. Ambas cabinas revisadas en 1440/768/390 px. Los resultados históricos que siguen no fueron sustituidos ni se ejecutaron de nuevo como auditoría completa.

[Informe de cabinas, alcance, límites y evidencia](CABIN_SEAT_MAP_REGRESSION.md). Limitaciones: Chromium local, sin dispositivo físico o correo externo; el estado numerado RESERVADA se probó en base aislada y el cupo retenido sin número en navegador. Sin cambios a DEF-001, lógica comercial o autorización. Sin commit/push/despliegue.


## Actualización de DEF-002 y DEF-003 — regresión focalizada sobre be8b607

**DEF-002 RESUELTO y DEF-003 RESUELTO** en el árbol local, sin commit ni despliegue. DEF-001 conserva su estado pendiente y no recibió cambios. La auditoría de 226 casos que sigue es histórica; sus resultados originales permanecen intactos.

Regresión nueva: **24 planificados; 23 ejecutados/PASS; 0 FAIL; 1 BLOCKED** (caducidad natural del enlace). No se ejecutaron nuevamente los 226 casos. [Detalle por caso](FUNCTIONAL_TEST_MATRIX.md#regresión-focalizada-posterior--def-002-y-def-003).

### Cambios implementados

- `frontend/src/pages/CheckInPage.tsx`: captura inicial síncrona más estado actualizable; observa cambios de React Router, `hashchange` y `popstate`, leyendo siempre el fragmento vigente del navegador. Elimina el token visible con `replaceState`, conserva el estado de historial y no interpreta esa limpieza como revocación. No introduce almacenamiento persistente.
- El cambio de acceso invalida la generación anterior y limpia tiquetes, selección, agrupación, avisos y estados de envío. La clave de los tiquetes desmonta el mapa anterior; su callback y las respuestas de check-in, descarga y solicitud de enlace comprueban la generación antes de modificar el acceso vigente. La paginación y `X-Checkin-Token` se conservan. Un token inválido no cae al listado propio del cliente.
- `backend/apps/sales/checkin.py`: mantiene firma, bytes PDF y reglas de elegibilidad. Una sola página horizontal de 200×90 mm, margen de 6 mm, cabecera de marca, ruta destacada, pasajero, fechas/horas locales, panel de vuelo/silla/clase/localizador y pie de tiquete. Ajuste y salto de línea preservan texto largo, incluso los máximos del modelo, sin recortes ni superposición en las pruebas.
- Marca reutilizada: avión Lucide Plane, palabra Alas y punto rosa de `Header.tsx`, capturados fielmente a PNG local en `backend/apps/sales/assets/alas-logo.png`. Disponible dentro del contexto `./backend`, sin red. Púrpura `#500099`, rosa `#ff4988`, lavanda `#f0e7fa`, tinta `#191524`, texto secundario `#625c70` y borde `#ded5e6`. Helvetica incorporada de ReportLab como sans-serif del documento, sin fuentes/dependencias nuevas.
- Clase: «Económica» / «Primera clase»; fechas `dd/mm/aaaa`; horas `HH:MM`, con «Salida · Hora local» y «Llegada · Hora local». Se muestran los valores locales ya calculados por el vuelo, sin recalcular cronología ni exponer identificadores IANA. No se inventan IATA, puertas, equipaje, QR ni datos operativos.

### Verificaciones realmente ejecutadas

- **59 pruebas backend PASS** sobre PostgreSQL de pruebas aislado: `apps/sales/tests/test_boarding_pass.py` y `apps/sales/tests/test_iteration03.py` (43,25 s en la ejecución final). Diez casos nuevos cubren formato, información completa, marca embebida, límites/superposición de texto, máximos de campos, elegibilidad y adjunto real mediante el correo en memoria. Las otras pruebas focalizadas preservan propiedad, permisos, check-in y acceso invitado. No se ejecutó la suite backend completa.
- **Ruff check y format** de los dos Python modificados: PASS. **`npm run build`: PASS**, con el aviso ya existente de bundle mayor a 500 kB.
- **15 escenarios de navegador PASS**, incluidas misma pestaña sin refresh, pestaña nueva, acceso desde otra cuenta, sustitución de enlaces, fragmento directo/historial, token inválido, respuestas tardías de listado/silla/check-in, grupo autenticado y restricción ROOT. La limpieza de URL en la página ya montada produjo una sola consulta con token, sin consulta accidental al listado propio.
- **8 comprobaciones PDF PASS**: siete documentos reales de descarga/adjunto y un fixture aislado de nombres/ciudades largos. Inspección de página única y tamaño, datos comparados (pasajero, código, ciudades, cuatro componentes fecha/hora, clase, silla actual, localizador y tiquete), marca embebida y ausencia de valores técnicos. Los PNG se abrieron para inspección visual de composición, contraste, acentos y legibilidad. El caso internacional llega al día siguiente en la hora local de Madrid; el de invitado refleja la silla cambiada a 26.
- El correo conserva el generador compartido. Se reinició únicamente el proceso worker para cargar el código nuevo, sin cambiar Docker ni configuración. Un check-in real de menor invitado produjo un adjunto con la marca nueva en la consola; se extrajo solo ese PDF, sin exportar el correo ni sus credenciales. La prueba automatizada confirma además la entrega del adjunto con el renderizador actual.

### Muestras y archivos

[PDF nacional invitado](evidence/boarding-domestic-guest.pdf), [nacional primera](evidence/boarding-domestic-first.pdf), [internacional](evidence/boarding-international.pdf), [menor](evidence/boarding-domestic-minor.pdf), [adjunto de correo](evidence/boarding-email.pdf), [vista final](evidence/boarding-international.png), [texto largo](evidence/boarding-long.png), [misma pestaña](evidence/boarding-guest-same-tab.png) y [invitado autenticado](evidence/boarding-guest-authenticated.png).

Archivos de producto modificados: `CheckInPage.tsx`, `checkin.py`, logo local y su nota de procedencia. Pruebas nuevas: `backend/apps/sales/tests/test_boarding_pass.py`; guiones `docs/design/verification/boarding-*`; actualizados los cuatro documentos/resultados QA y evidencias representativas. Sin migraciones, cambios de dependencias, endpoints, contratos, reglas de negocio, configuración Docker/Render ni rediseños adicionales.

### Límites y cierre

Token vencido: **BLOCKED**, porque los vuelos aún no salieron; no se manipuló reloj ni vigencia para aparentar evidencia. Navegador Chromium local; no se acredita otro navegador o equipo físico. Correos exclusivamente consola y memoria, sin entrega SMTP externa. El fixture de texto largo es aislado, no una compra persistida. Las muestras y enlaces de ejecución corresponden a vuelos reales de prueba cuya ventana termina al salir el vuelo.

Los enlaces funcionan sin refrescar, el acceso invitado sigue aislado del listado propio, los cambios de silla y el check-in siguen operativos y el pasabordo presenta la identidad Alas con datos precisos en las muestras examinadas. Descargas autenticadas, invitadas y adjuntos utilizan el mismo generador. Los dos defectos aprobados quedan cerrados para los escenarios ejecutados; la comprobación natural de caducidad queda explícitamente pendiente. Aplicación local en ejecución; sin commit, push o despliegue.

---

## Auditoría histórica original (resultados preservados)


Fecha: 7 de diciembre de 2026, America/Bogota. Rama `main`; commit auditado `381965731613ae7d6e63c843a5aab061d34f67e6`. Auditoría funcional local con observaciones pendientes; no equivale a certificación de producción.

## Resultado ejecutivo

**Los recorridos comerciales principales pasaron.** No se observó un bloqueo P0/P1 en las operaciones ordinarias ejecutadas. La aceptación completa queda pendiente de dos defectos P2, una mejora P3 y los límites de cobertura declarados. El plan no se implementó.

Planificados **226**; ejecutados **215**; PASS **212**; FAIL **3**; BLOCKED **5**; NOT EXECUTED **6**; NOT APPLICABLE **0**. Tres casos fallidos corresponden a tres defectos: P0=0, P1=0, P2=2, P3=1.

## Entorno y método

Django/DRF real en Docker, PostgreSQL 17.11, Python 3.13.16, worker activo y Vite en http://localhost:5173; API en http://localhost:8000. Chromium de Playwright headless; viewport principal 1440×1000 y responsive 1440/768/390 px (altura 1000; caso adicional 390×844). Se usó el volumen local existente, conservando sus datos sintéticos históricos y añadiendo fixtures mediante la interfaz. No es una base vacía ni producción.

Se navegaron pantallas, llenaron formularios y confirmaron operaciones reales, sin simular respuestas comerciales. Lecturas de respuestas de red y GET autenticados corroboraron importes, inventario y persistencia; no sustituyeron las acciones de usuario. Las esperas y selectores incorrectos del arnés se corrigieron y repitieron. No se repitió la suite backend histórica de 795 pruebas ni otra auditoría de código.

Correos exclusivamente por consola: se inspeccionaron verificación, recuperación, OTP, tiquetes, invitación, cambios de vuelo, cancelación, reubicación, resolución, pasabordo y soporte. [Resumen sin cuerpos ni tokens](evidence/MAIL-summary.json). No se envió correo real. No se almacenan contraseñas, OTP, enlaces secretos o números completos de tarjeta en los informes. Las capturas enmascaran entradas; rectángulos magenta son máscaras de evidencia, no defectos visuales. Las capturas de página completa pueden desplazar visualmente elementos sticky; no se contabilizó ese artefacto como defecto.

## Dependencias

- React Router y react-router-dom ya estaban en **7.18.5** en el commit inicial: comprobados mediante `npm ls`; no fue necesario cambiar manifest ni lockfile.
- `setuptools==84.1.0` incorporado a `backend/requirements/tools.in`; `tools.txt` y `development.txt` regenerados mediante `backend/scripts/compile_requirements.sh`, conservando hashes reales. Sin actualizaciones ajenas.
- Imágenes backend/worker reconstruidas y reiniciadas conservando volúmenes. Versión instalada 84.1.0 y `pip check` correctos.
- `npm audit`: **0 vulnerabilidades**. `pip-audit -r backend/requirements/development.txt`: **sin vulnerabilidades conocidas** en la ejecución. `npm run build`: **PASS**, con aviso de tamaño de bundle superior a 500 kB. Son resultados locales de esta ejecución, no una promesa sobre avisos futuros.

## Resultados por rol

| Rol | Resultado observado |
|---|---|
| Visitante | Inicio, búsqueda, noticias, registro, verificación, recuperación, chatbot y acceso invitado funcionales; filtros de precio ausentes y activación del enlace en la misma pestaña pendientes. |
| Cliente no verificado | Login posible con restricciones visibles de operaciones protegidas; verificación habilita el flujo. |
| Cliente verificado nuevo | Registro con imagen y ubicación, verificación desde consola, tarjeta sintética, depósito y compra real completados. Perfil, retiro OTP y recuperación comprobados. |
| Cliente existente | Reservas, conversión, compras grupales, historial, cancelaciones, reubicación, reembolsos, sillas, check-in y PDF comprobados. Mensajería privada y recomendaciones funcionales. |
| Administrador | Rutas, programación, edición, promociones, cancelación con impacto y respuesta de soporte comprobadas. Finalización de vuelo histórico elegible pasó. |
| ROOT | Alta, edición, estado y credenciales de administradores; filtros, contraseña propia y restricciones comerciales comprobados. Contraseña inicial ROOT restaurada y login probado. |

## Recorridos principales y consistencia comercial

La cuenta nueva A verificó su correo, abonó 2.000.000 COP y compró ida económica promocional por 80.000 COP. Un segundo abono de 1.000 COP mediante doble clic produjo un solo movimiento. Compra nacional de ida y regreso para dos personas: 410.000 COP y cuatro tiquetes; internacional de ida y regreso en primera para dos: 1.220.000 COP y cuatro tiquetes. La muestra cubre ambas clases, trayectos simples/completos, nacional/internacional, un viajero y grupos con menores; no todas las combinaciones posibles.

Se crearon seis reservas mediante UI sin débito. La reserva 1 se convirtió en compra MAYNS3 por 100.000 COP sin consumir nuevamente el cupo; la cancelación de otra reserva devolvió disponibilidad sin abonar dinero. Compra con saldo insuficiente rechazada. Los importes de compra se contrastaron con la cotización y los movimientos.

La compra A7VD0B produjo tres tiquetes; se cambiaron sillas mediante UI (adulto 26, invitado 27), se confirmó check-in para los tres y se descargaron PDF reales. El acceso invitado mostró solo su tiquete incluso abierto desde otra cuenta. PDF legible y coherente; presentación pendiente DEF-003.

La cancelación administrativa condujo a reubicación grupal P24JGA en XX0014 sin cobro adicional; E1OL89 devolvió 90.000 COP sin alternativa; S08HWU devolvió 255.000 COP incluyendo ambos trayectos. DX2A30 devolvió sus 160.000 COP originales aunque la tarifa de primera había cambiado a 165.000 COP. El cambio de fecha que invierte el orden de ida y regreso dejó resolución pendiente visible, sin presentarse como un itinerario normal válido.

## Responsive y presentación

Doce casos agrupados recorrieron pantallas de visitante, cliente, administrador y ROOT en tres anchos. Sin desbordamiento horizontal global ni undefined/NaN en esas pantallas. En móvil las tablas administrativas usan su contenedor; esto no acredita toda interacción con columnas fuera de vista. Se añadió filtrado del historial con compras reales a 390 px. Inspección visual directa de capturas móviles y PDF, además de métricas del navegador. No se probaron equipos físicos, Safari o Firefox.

No se encontró lenguaje académico o simulado en las respuestas y correos examinados. El pasabordo expone etiquetas técnicas y carece de identidad Alas: DEF-003. No se propone rediseño general.

## Defectos

| ID | Prioridad | Observación | Impacto |
|---|---|---|---|
| DEF-001 | P2 | Sin filtro mínimo/máximo de precio ni ordenamiento en búsqueda pública. | Impide demostrar esos controles; buscar y comprar sigue funcionando. |
| DEF-002 | P2 | Enlace invitado abierto sobre `/check-in` en la misma pestaña cambia hash pero no carga tiquete hasta refrescar. | Interrumpe esa variante de acceso; abrir en pestaña nueva funciona. |
| DEF-003 | P3 | PDF sin identidad Alas; clase e identificador de zona horaria técnicos. | Presentación del documento; datos y descarga correctos. |

## Cobertura pendiente

Los cinco casos BLOCKED y seis NOT EXECUTED se enumeran individualmente en la matriz. No se acreditan caducidad natural de reserva, OTP o enlaces, entrega externa, carreras simultáneas por último cupo/silla, agotamiento total, finalización de vuelo nuevo con pasajeros ni el producto cartesiano completo. No se adelantó el reloj ni alteraron registros para aparentar evidencia. El registro usa la política local de prueba configurada en Compose; no se acredita una política productiva aprobada ni despliegue.

## Preparación para presentación

- ¿Puede un cliente nuevo registrarse, verificarse y comprar? **Sí, observado con cuenta nueva y correo de consola.**
- ¿Puede un cliente existente reservar y convertir en compra? **Sí.**
- ¿Puede gestionar viajes, check-in y pasabordos? **Sí en los casos ejecutados**, con DEF-002 y DEF-003 pendientes.
- ¿Puede administración gestionar vuelos, promociones y cancelaciones? **Sí.**
- ¿Puede el afectado obtener reubicación y reembolso? **Sí**, incluyendo grupo, ausencia de alternativas y devolución de ida/regreso.
- ¿Puede ROOT gestionar administradores sin acceso comercial? **Sí en las rutas probadas.**
- ¿Son coherentes los flujos principales? **Sí en la muestra ejecutada; aceptación condicionada**, sin afirmar cobertura total.
- ¿Qué impediría una presentación exitosa? No se observó un bloqueo general. Una demostración que exija filtros de precio fallará; abrir el enlace invitado en la misma pestaña requiere refrescar. Correo externo no está preparado ni verificado; la demostración local usa consola y vuelos dentro de su ventana real.
- ¿Qué puede diferirse? Identidad/etiquetas del PDF (P3), si se acepta expresamente su presentación actual. Resolver primero DEF-001/002 y repetir regresión dirigida.

## Entrega

[Matrix completa](FUNCTIONAL_TEST_MATRIX.md), [plan de correcciones](FUNCTIONAL_CORRECTION_PLAN.md), [resultados estructurados](FUNCTIONAL_RESULTS.json) y [evidencias](evidence/). Solo dependencias autorizadas, guiones, evidencia y documentación QA modificados. Sin cambios funcionales, commits, push ni despliegue. Aplicación local dejada en ejecución.

## Resumen por módulo

| Módulo | Total | Pass | Fail | Blocked | Not executed |
|---|---:|---:|---:|---:|---:|
| Administración | 1 | 1 | 0 | 0 | 0 |
| Autenticación y recuperación | 6 | 6 | 0 | 0 | 0 |
| Autorización | 7 | 7 | 0 | 0 | 0 |
| Billetera y medios de pago | 11 | 11 | 0 | 0 | 0 |
| Búsqueda | 8 | 7 | 1 | 0 | 0 |
| Cancelaciones voluntarias | 2 | 2 | 0 | 0 | 0 |
| Cancelación de aerolínea | 4 | 4 | 0 | 0 | 0 |
| Chatbot | 14 | 14 | 0 | 0 | 0 |
| Check-in invitado | 8 | 6 | 1 | 1 | 0 |
| Check-in y sillas | 4 | 3 | 0 | 0 | 1 |
| Compras | 12 | 10 | 0 | 0 | 2 |
| Conversión de reservas | 2 | 2 | 0 | 0 | 0 |
| Edición de vuelos | 3 | 3 | 0 | 0 | 0 |
| Historial de viajes | 1 | 1 | 0 | 0 | 0 |
| Mensajería | 5 | 5 | 0 | 0 | 0 |
| Navegación pública | 2 | 2 | 0 | 0 | 0 |
| Noticias | 1 | 1 | 0 | 0 | 0 |
| Notificaciones por correo | 13 | 12 | 0 | 1 | 0 |
| Pasabordos | 4 | 3 | 1 | 0 | 0 |
| Perfil | 4 | 4 | 0 | 0 | 0 |
| Promociones | 3 | 3 | 0 | 0 | 0 |
| ROOT y administradores | 18 | 18 | 0 | 0 | 0 |
| Recomendaciones | 2 | 2 | 0 | 0 | 0 |
| Reembolsos de aerolínea | 3 | 3 | 0 | 0 | 0 |
| Registro y verificación | 24 | 23 | 0 | 1 | 0 |
| Reservas | 8 | 6 | 0 | 1 | 1 |
| Responsive | 13 | 12 | 0 | 0 | 1 |
| Retiros | 9 | 8 | 0 | 1 | 0 |
| Reubicaciones | 1 | 1 | 0 | 0 | 0 |
| Rutas | 6 | 6 | 0 | 0 | 0 |
| Validación de pasajeros | 10 | 10 | 0 | 0 | 0 |
| Vuelos | 15 | 15 | 0 | 0 | 0 |
| Vuelos realizados | 2 | 1 | 0 | 0 | 1 |
| **TOTAL** | **226** | **212** | **3** | **5** | **6** |
