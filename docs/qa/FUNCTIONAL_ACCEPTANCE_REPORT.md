# Informe de aceptación funcional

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
