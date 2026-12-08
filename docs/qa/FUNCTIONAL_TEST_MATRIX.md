# Matriz de aceptación funcional

Este documento conserva tres ejecuciones separadas: auditoría histórica (226 casos), corrección de pasabordo/acceso invitado (24) y cabinas/códigos (24). Cada resumen pertenece a su fase; no indica que los casos anteriores se hayan ejecutado otra vez.

Fecha: 7 de diciembre de 2026 (America/Bogota). Estados finales tras las repeticiones. PASS acredita las aserciones descritas, no todas las variantes posibles. Casos agrupados indican sus pantallas o datos en Entrada. Los fallos de selectores del arnés se repitieron; no se contabilizan como defectos del producto.

Planificados: 226. Ejecutados: 215. PASS: 212. FAIL: 3. BLOCKED: 5. NOT EXECUTED: 6. NOT APPLICABLE: 0.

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

## Casos

### ADM-001 — Login y acceso a gestión

- Módulo / rol: Administración / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión con administrador sintético. → Abrir gestión de vuelos.
- Esperado: Cumplir el escenario «Login y acceso a gestión» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Login y acceso a gestión.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### AUTH-004 — Credenciales incorrectas rechazadas sin excepción interna

- Módulo / rol: Autenticación y recuperación / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Introducir correo A y clave inválida. → Intentar iniciar sesión.
- Esperado: Cumplir el escenario «Credenciales incorrectas rechazadas sin excepción interna» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Credenciales incorrectas rechazadas sin excepción interna.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### AUTH-005 — Recuperación genera mensaje local y enlace accesible

- Módulo / rol: Autenticación y recuperación / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Completar correo A y enviar instrucciones. → Leer correo del worker local. → Abrir enlace en navegador.
- Esperado: Cumplir el escenario «Recuperación genera mensaje local y enlace accesible» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Instrucciones reales de consola y formulario de restablecimiento accesible.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### AUTH-006 — Restablecer contraseña y entrar con la nueva

- Módulo / rol: Autenticación y recuperación / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir enlace del correo local. → Introducir nueva contraseña y confirmar. → Guardar e iniciar sesión con nueva credencial.
- Esperado: Cumplir el escenario «Restablecer contraseña y entrar con la nueva» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Restablecimiento confirmado y login con contraseña nueva completado.
- Estado: **PASS**. Defecto: —.
- Evidencia: [AUTH-006-password-reset.png](evidence/AUTH-006-password-reset.png)

### AUTH-007 — Contraseña anterior rechazada

- Módulo / rol: Autenticación y recuperación / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Intentar login A con contraseña anterior.
- Esperado: Cumplir el escenario «Contraseña anterior rechazada» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Contraseña anterior rechazada.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### AUTH-008 — Enlace de recuperación consumido rechazado

- Módulo / rol: Autenticación y recuperación / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir enlace. → Introducir contraseña válida y confirmar. → Comprobar rechazo comprensible.
- Esperado: Cumplir el escenario «Enlace de recuperación consumido rechazado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Enlace de recuperación consumido rechazado.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### AUTH-009 — Enlace de recuperación inválido rechazado

- Módulo / rol: Autenticación y recuperación / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir enlace. → Introducir contraseña válida y confirmar. → Comprobar rechazo comprensible.
- Esperado: Cumplir el escenario «Enlace de recuperación inválido rechazado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Enlace de recuperación inválido rechazado.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ADM-002 — Restringir /billetera

- Módulo / rol: Autorización / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Navegar directamente a /billetera
- Esperado: Cumplir el escenario «Restringir /billetera» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Restringir /billetera.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ADM-003 — Restringir /administradores

- Módulo / rol: Autorización / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Navegar directamente a /administradores
- Esperado: Cumplir el escenario «Restringir /administradores» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Restringir /administradores.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VIS-R1 — Restringir URL privada /perfil

- Módulo / rol: Autorización / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Restringir URL privada /perfil» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Restringir URL privada /perfil.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VIS-R2 — Restringir URL privada /billetera

- Módulo / rol: Autorización / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Restringir URL privada /billetera» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Restringir URL privada /billetera.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VIS-R3 — Restringir URL privada /mis-viajes

- Módulo / rol: Autorización / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Restringir URL privada /mis-viajes» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Restringir URL privada /mis-viajes.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VIS-R4 — Restringir URL privada /mensajes

- Módulo / rol: Autorización / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Restringir URL privada /mensajes» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Restringir URL privada /mensajes.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VIS-R5 — Restringir URL privada /administradores

- Módulo / rol: Autorización / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Restringir URL privada /administradores» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Restringir URL privada /administradores.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PAY-001 — Alta de tarjeta vacía rechazada

- Módulo / rol: Billetera y medios de pago / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Enviar formulario de tarjeta vacío.
- Esperado: Cumplir el escenario «Alta de tarjeta vacía rechazada» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Alta de tarjeta vacía rechazada.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PAY-002 — Rechazar tarjeta de menos de 16 dígitos

- Módulo / rol: Billetera y medios de pago / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir formulario financiero. → Completar campos y confirmar por la interfaz.
- Esperado: Cumplir el escenario «Rechazar tarjeta de menos de 16 dígitos» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar tarjeta de menos de 16 dígitos.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PAY-003 — Rechazar vencimiento pasado

- Módulo / rol: Billetera y medios de pago / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir formulario financiero. → Completar campos y confirmar por la interfaz.
- Esperado: Cumplir el escenario «Rechazar vencimiento pasado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar vencimiento pasado.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PAY-004 — Rechazar CVV incompleto y facturación ausente

- Módulo / rol: Billetera y medios de pago / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir formulario financiero. → Completar campos y confirmar por la interfaz.
- Esperado: Cumplir el escenario «Rechazar CVV incompleto y facturación ausente» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar CVV incompleto y facturación ausente.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PAY-005 — Registrar tarjeta sintética válida sin transmitir CVV

- Módulo / rol: Billetera y medios de pago / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir formulario financiero. → Completar campos y confirmar por la interfaz.
- Esperado: Cumplir el escenario «Registrar tarjeta sintética válida sin transmitir CVV» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Tarjeta guardada; solo últimos cuatro dígitos visibles; petición sin CVV.
- Estado: **PASS**. Defecto: —.
- Evidencia: [PAY-005-card-masked.png](evidence/PAY-005-card-masked.png)

### WAL-001 — No depositar sin seleccionar medio

- Módulo / rol: Billetera y medios de pago / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir formulario financiero. → Completar campos y confirmar por la interfaz.
- Esperado: Cumplir el escenario «No depositar sin seleccionar medio» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: No depositar sin seleccionar medio.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WAL-002 — Rechazar depósito 0 COP

- Módulo / rol: Billetera y medios de pago / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir formulario financiero. → Completar campos y confirmar por la interfaz.
- Esperado: Cumplir el escenario «Rechazar depósito 0 COP» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Confirmación deshabilitada para monto inválido.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WAL-003 — Rechazar depósito -1000 COP

- Módulo / rol: Billetera y medios de pago / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir formulario financiero. → Completar campos y confirmar por la interfaz.
- Esperado: Cumplir el escenario «Rechazar depósito -1000 COP» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Confirmación deshabilitada para monto inválido.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WAL-004 — Rechazar depósito 999 COP

- Módulo / rol: Billetera y medios de pago / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir formulario financiero. → Completar campos y confirmar por la interfaz.
- Esperado: Cumplir el escenario «Rechazar depósito 999 COP» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Confirmación deshabilitada para monto inválido.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WAL-005 — Depósito de 2.000.000 COP confirmado y persistente

- Módulo / rol: Billetera y medios de pago / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Caso qa-wallet: completar depósito y confirmar. → Esperar actualización asíncrona. → Recargar y revisar saldo y movimiento.
- Esperado: Cumplir el escenario «Depósito de 2.000.000 COP confirmado y persistente» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Saldo final 2.000.000 COP y un movimiento de depósito persistente; se esperó actualización de interfaz.
- Estado: **PASS**. Defecto: —.
- Evidencia: [WAL-005-deposit.png](evidence/WAL-005-deposit.png)

### WAL-006 — Doble clic ordinario no duplica depósito

- Módulo / rol: Billetera y medios de pago / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Elegir tarjeta y 1000 COP. → Abrir confirmación y hacer doble clic. → Esperar saldo persistente.
- Esperado: Cumplir el escenario «Doble clic ordinario no duplica depósito» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Un único abono de 1000 COP: saldo 2.001.000 COP.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### SEA-001 — Búsqueda de ida desde inicio

- Módulo / rol: Búsqueda / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Búsqueda de ida desde inicio» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Búsqueda de ida desde inicio.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### SEA-002 — Búsqueda ida/regreso y reapertura conserva regreso

- Módulo / rol: Búsqueda / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Búsqueda ida/regreso y reapertura conserva regreso» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Búsqueda ida/regreso y reapertura conserva regreso.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### SEA-003 — Tres pasajeros y primera clase

- Módulo / rol: Búsqueda / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Tres pasajeros y primera clase» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Tres pasajeros y primera clase.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### SEA-004 — Cambiar ida verifica regreso compatible

- Módulo / rol: Búsqueda / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Cambiar ida verifica regreso compatible» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Cambiar ida verifica regreso compatible.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### SEA-005 — Limpiar criterios y parámetros

- Módulo / rol: Búsqueda / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Limpiar criterios y parámetros» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Limpiar criterios y parámetros.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### SEA-006 — Fecha sin vuelos muestra vacío comprensible

- Módulo / rol: Búsqueda / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Fecha sin vuelos muestra vacío comprensible» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Fecha sin vuelos muestra vacío comprensible.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### SEA-007 — Disponibilidad de filtro de precio y ordenamiento

- Módulo / rol: Búsqueda / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Disponibilidad de filtro de precio y ordenamiento» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: No se muestra filtro de precio mínimo en la búsqueda pública.
- Estado: **FAIL**. Defecto: DEF-001.
- Evidencia: [SEA-007-failure.png](evidence/SEA-007-failure.png)

### SEA-008 — Origen y destino iguales no seleccionables

- Módulo / rol: Búsqueda / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Origen y destino iguales no seleccionables» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Origen y destino iguales no seleccionables.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### CAN-001 — Cancelar reserva de primera clase sin movimiento financiero

- Módulo / rol: Cancelaciones voluntarias / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Cancelar RES-002 desde historial. → Confirmar diálogo. → Comparar cupos y saldo.
- Esperado: Cumplir el escenario «Cancelar reserva de primera clase sin movimiento financiero» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Reserva cancelada, dos cupos liberados y saldo conservado.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### CAN-002 — Cancelar compra elegible y abonar importe pagado

- Módulo / rol: Cancelaciones voluntarias / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Seleccionar compra promocional H5F3JS. → Cancelar y reembolsar. → Confirmar importe, saldo y movimiento.
- Esperado: Cumplir el escenario «Cancelar compra elegible y abonar importe pagado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Cancelación y reembolso exacto de 80.000 COP, conforme al precio promocional pagado.
- Estado: **PASS**. Defecto: —.
- Evidencia: [CAN-002-refunded.png](evidence/CAN-002-refunded.png)

### AIR-001 — Cancelar vuelo XX0013

- Módulo / rol: Cancelación de aerolínea / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelo XX0013
- Pasos: Seleccionar Cancelar en vuelo comprado. → Introducir motivo. → Revisar impacto y confirmar. → Comprobar estado cancelado.
- Esperado: Cumplir el escenario «Cancelar vuelo XX0013» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Cancelación confirmada y estado Cancelado visible.
- Estado: **PASS**. Defecto: —.
- Evidencia: [AIR-001-cancelled.png](evidence/AIR-001-cancelled.png)

### AIR-002 — Cancelar vuelo XX0015

- Módulo / rol: Cancelación de aerolínea / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelo XX0015
- Pasos: Seleccionar Cancelar en vuelo comprado. → Introducir motivo. → Revisar impacto y confirmar. → Comprobar estado cancelado.
- Esperado: Cumplir el escenario «Cancelar vuelo XX0015» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Cancelación confirmada y estado Cancelado visible.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### AIR-003 — Cancelar vuelo XX0016

- Módulo / rol: Cancelación de aerolínea / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelo XX0016
- Pasos: Seleccionar Cancelar en vuelo comprado. → Introducir motivo. → Revisar impacto y confirmar. → Comprobar estado cancelado.
- Esperado: Cumplir el escenario «Cancelar vuelo XX0016» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Cancelación confirmada y estado Cancelado visible.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### AIR-004 — Cancelar vuelo con compra anterior a cambio tarifario

- Módulo / rol: Cancelación de aerolínea / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Compra DX2A30 pagada a tarifa primera original 160000 COP.
- Pasos: Cancelar XX0008. → Revisar impacto y confirmar definitivamente. → Comprobar estado cancelado.
- Esperado: Cumplir el escenario «Cancelar vuelo con compra anterior a cambio tarifario» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Cancelar vuelo con compra anterior a cambio tarifario.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-001 — ¿Qué destinos tienen disponibles?

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: ¿Qué destinos tienen disponibles?
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «¿Qué destinos tienen disponibles?» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Consulta las ciudades y rutas disponibles en nuestro catálogo de vuelos.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-002 — ¿Tienen vuelos internacionales?

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: ¿Tienen vuelos internacionales?
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «¿Tienen vuelos internacionales?» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: ¿Desde qué ciudad deseas viajar?
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-003 — Quiero buscar un vuelo de Bogotá a Pereira

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Quiero buscar un vuelo de Bogotá a Pereira
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «Quiero buscar un vuelo de Bogotá a Pereira» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: ¿Solo ida o ida y regreso?
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-004 — ¿Cómo puedo reservar tiquetes?

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: ¿Cómo puedo reservar tiquetes?
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «¿Cómo puedo reservar tiquetes?» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Las reservas retienen cupos sin cobrar tu billetera. Vencen como máximo a las 24 horas o al corte previo al vuelo. Convierte la reserva aceptando el precio vigente. Para esta operación inicia sesión o crea una cuenta. Puedes buscar vuelos sin registrarte. ¿Desde qué ciudad deseas viajar?
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-005 — ¿Cómo compro un vuelo?

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: ¿Cómo compro un vuelo?
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «¿Cómo compro un vuelo?» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: ¿Desde qué ciudad deseas viajar?
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-006 — ¿Cómo hago check-in?

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: ¿Cómo hago check-in?
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «¿Cómo hago check-in?» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: El check-in abre 24 horas antes del vuelo y cierra a la salida. Si no tienes cuenta, solicita el enlace de acceso del viajero en Check-in; no envíes identificación aquí.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-007 — ¿Cuánto equipaje puedo llevar?

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: ¿Cuánto equipaje puedo llevar?
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «¿Cuánto equipaje puedo llevar?» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: No pude identificar tu solicitud. Puedes elegir una opción, buscar vuelos o contactar soporte desde tu cuenta.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-008 — ¿Cómo me registro?

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: ¿Cómo me registro?
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «¿Cómo me registro?» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Crea tu cuenta de cliente y verifica tu correo para continuar con operaciones comerciales.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-009 — ¿Cómo inicio sesión?

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: ¿Cómo inicio sesión?
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «¿Cómo inicio sesión?» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: No pude identificar tu solicitud. Puedes elegir una opción, buscar vuelos o contactar soporte desde tu cuenta.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-010 — ¿Cómo recargo mi billetera?

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: ¿Cómo recargo mi billetera?
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «¿Cómo recargo mi billetera?» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Consulta el saldo y los movimientos en tu billetera. Las operaciones se registran en tu billetera. Para esta operación inicia sesión o crea una cuenta. Puedes buscar vuelos sin registrarte.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-011 — ¿Cómo cancelo y solicito reembolso?

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: ¿Cómo cancelo y solicito reembolso?
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «¿Cómo cancelo y solicito reembolso?» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Revisa la cancelación y sus condiciones en la aplicación. La elegibilidad del reembolso la valida el sistema; los abonos aprobados van a la billetera del comprador. Para esta operación inicia sesión o crea una cuenta. Puedes buscar vuelos sin registrarte.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-012 — Necesito viajar en un submarino

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Necesito viajar en un submarino
- Pasos: Abrir asistente. → Escribir pregunta y enviar. → Leer respuesta y acciones.
- Esperado: Cumplir el escenario «Necesito viajar en un submarino» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: ¿Desde qué ciudad deseas viajar?
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### BOT-013 — Cerrar/reabrir y reiniciar conversación

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Minimizar asistente. → Reabrir. → Reiniciar conversación.
- Esperado: Cumplir el escenario «Cerrar/reabrir y reiniciar conversación» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Cerrar/reabrir y reiniciar conversación.
- Estado: **PASS**. Defecto: —.
- Evidencia: [BOT-013-assistant.png](evidence/BOT-013-assistant.png)

### BOT-014 — Búsqueda guiada con navegación y criterios preservados

- Módulo / rol: Chatbot / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Indicar Bogotá a Pereira. → Elegir solo ida, fecha, un pasajero y económica. → Abrir acción Buscar vuelos.
- Esperado: Se abren resultados con todos los parámetros indicados.
- Real: Comprobación visible y aserciones del guion superadas para: Búsqueda guiada con navegación y criterios preservados.
- Estado: **PASS**. Defecto: —.
- Evidencia: [BOT-014-guided.png](evidence/BOT-014-guided.png)

### GST-001 — Solicitud con datos inexistentes responde de forma neutral

- Módulo / rol: Check-in invitado / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Ingresar localizador inexistente, documento y correo sintéticos. → Solicitar enlace.
- Esperado: Cumplir el escenario «Solicitud con datos inexistentes responde de forma neutral» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Solicitud con datos inexistentes responde de forma neutral.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### GST-002 — Solicitar enlace real para pasajero ajeno al comprador

- Módulo / rol: Check-in invitado / Pasajero sin cuenta.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Pasajero PUR-005-2, tipo TI; compra A7VD0B.
- Pasos: Ingresar localizador A7VD0B, documento de pasajero 3 y correo asociado. → Solicitar enlace y leer correo de worker local.
- Esperado: Cumplir el escenario «Solicitar enlace real para pasajero ajeno al comprador» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Mensaje local de acceso autorizado generado para el pasajero.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### GST-003 — Enlace expone únicamente su tiquete autorizado

- Módulo / rol: Check-in invitado / Pasajero sin cuenta.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir enlace real en página nueva. → Esperar carga de tiquetes. → Comprobar un único tiquete y ausencia de compras ajenas.
- Esperado: Cumplir el escenario «Enlace expone únicamente su tiquete autorizado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Solo A7VD0B-03 visible; tiquetes ajenos ausentes. La comprobación esperó al fin de la carga.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### GST-004 — Cambiar silla mediante acceso invitado

- Módulo / rol: Check-in invitado / Pasajero sin cuenta.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir mapa del pasajero autorizado. → Seleccionar silla disponible y comprobar asignación.
- Esperado: Cumplir el escenario «Cambiar silla mediante acceso invitado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Cambio de silla de invitado confirmado a silla 27.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### GST-005 — Check-in individual de invitado

- Módulo / rol: Check-in invitado / Pasajero sin cuenta.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Seleccionar su único tiquete. → Confirmar check-in. → Observar pasabordo disponible.
- Esperado: Cumplir el escenario «Check-in individual de invitado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Check-in individual de invitado.
- Estado: **PASS**. Defecto: —.
- Evidencia: [GST-005-checked-in.png](evidence/GST-005-checked-in.png)

### GST-006 — Enlace invitado prevalece sobre sesión de otro cliente

- Módulo / rol: Check-in invitado / CLIENTE distinto del comprador.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión A. → Abrir enlace de pasajero comprado por otro cliente. → Comprobar alcance exclusivo.
- Esperado: Cumplir el escenario «Enlace invitado prevalece sobre sesión de otro cliente» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Enlace invitado prevalece sobre sesión de otro cliente.
- Estado: **PASS**. Defecto: —.
- Evidencia: [GST-006-authenticated-guest.png](evidence/GST-006-authenticated-guest.png)

### GST-007 — Activar enlace invitado desde la misma pantalla de check-in

- Módulo / rol: Check-in invitado / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir la pantalla indicada. → Ejecutar interacción real. → Comprobar resultado visible.
- Esperado: Cumplir el escenario «Activar enlace invitado desde la misma pantalla de check-in» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: El enlace cambia la URL pero no carga el tiquete invitado en la misma pestaña.
- Estado: **FAIL**. Defecto: DEF-002.
- Evidencia: [GST-007-same-tab.png](evidence/GST-007-same-tab.png)

### TIME-004 — Caducidad natural del enlace de invitado

- Módulo / rol: Check-in invitado / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Caducidad natural del enlace de invitado.
- Real: No se esperó la caducidad del enlace; autorización y uso real sí probados.
- Estado: **BLOCKED**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### CHK-001 — Vuelo fuera de ventana restringe check-in

- Módulo / rol: Check-in y sillas / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir Check-in. → Seleccionar compra futura de primera clase. → Intentar selección de tiquete.
- Esperado: Cumplir el escenario «Vuelo fuera de ventana restringe check-in» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Vuelo fuera de ventana restringe check-in.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### CHK-002 — Check-in grupal de dos pendientes persiste

- Módulo / rol: Check-in y sillas / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Elegir compra A7VD0B. → Seleccionar dos pendientes, adulto y menor. → Confirmar y recargar.
- Esperado: Cumplir el escenario «Check-in grupal de dos pendientes persiste» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Tres tiquetes confirmados y pasabordos disponibles tras recarga.
- Estado: **PASS**. Defecto: —.
- Evidencia: [CHK-002-group.png](evidence/CHK-002-group.png)

### PEND-003 — Competencia simultánea entre dos viajeros por la misma silla

- Módulo / rol: Check-in y sillas / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Competencia simultánea entre dos viajeros por la misma silla.
- Real: Cambios y persistencia comprobados secuencialmente; carrera simultánea no ejecutada.
- Estado: **NOT EXECUTED**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### SEA-CHA1 — Cambiar silla propia disponible dentro de la clase

- Módulo / rol: Check-in y sillas / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir mapa del primer pasajero. → Comprobar sillas no elegibles deshabilitadas. → Elegir silla disponible. → Recargar y comprobar persistencia.
- Esperado: Cumplir el escenario «Cambiar silla propia disponible dentro de la clase» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Silla 26 asignada y persistente; controles ocupados/de otra clase deshabilitados.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PEND-001 — Competencia simultánea entre clientes por el último cupo

- Módulo / rol: Compras / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Competencia simultánea entre clientes por el último cupo.
- Real: No ejecutado en navegador; el doble clic ordinario sí fue comprobado. No se repitió auditoría de concurrencia backend.
- Estado: **NOT EXECUTED**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PEND-006 — Cruce exhaustivo de todas las combinaciones destino, clase, trayecto y cantidad

- Módulo / rol: Compras / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Cruce exhaustivo de todas las combinaciones destino, clase, trayecto y cantidad.
- Real: Muestra principal cubre ambas clases, ida y regreso, nacional e internacional, individual y grupos; no todo el producto cartesiano.
- Estado: **NOT EXECUTED**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PUR-001 — Comprar ida ECONOMICA, 1 pasajeros, out2

- Módulo / rol: Compras / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: XX0008; documentos PUR-001; correo sintético de pasajero.
- Pasos: Buscar y seleccionar itinerario. → Completar adulto/menor y emergencia. → Revisar cotización y saldo. → Pagar con billetera y confirmar. → Revisar confirmación e historial tras recarga.
- Esperado: Cumplir el escenario «Comprar ida ECONOMICA, 1 pasajeros, out2» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Compra H5F3JS; 1 tiquetes ECONOMICA; débito exacto 80000.00 COP.
- Estado: **PASS**. Defecto: —.
- Evidencia: [PUR-001-confirmed.png](evidence/PUR-001-confirmed.png)

### PUR-002 — Comprar ida PRIMERA_CLASE, 1 pasajeros, out2

- Módulo / rol: Compras / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: XX0008; documentos PUR-002; correo sintético de pasajero.
- Pasos: Buscar y seleccionar itinerario. → Completar adulto/menor y emergencia. → Revisar cotización y saldo. → Pagar con billetera y confirmar. → Revisar confirmación e historial tras recarga.
- Esperado: Cumplir el escenario «Comprar ida PRIMERA_CLASE, 1 pasajeros, out2» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Compra DX2A30; 1 tiquetes PRIMERA_CLASE; débito exacto 160000.00 COP.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PUR-003 — Comprar ida/regreso ECONOMICA, 2 pasajeros, out

- Módulo / rol: Compras / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: XX0007/XX0009; documentos PUR-003; correo sintético de pasajero.
- Pasos: Buscar y seleccionar itinerario. → Completar adulto/menor y emergencia. → Revisar cotización y saldo. → Pagar con billetera y confirmar. → Revisar confirmación e historial tras recarga.
- Esperado: Cumplir el escenario «Comprar ida/regreso ECONOMICA, 2 pasajeros, out» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Compra J4N0F8; 4 tiquetes ECONOMICA; débito exacto 410000.00 COP.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PUR-004 — Comprar ida/regreso PRIMERA_CLASE, 2 pasajeros, intl

- Módulo / rol: Compras / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: XX0010/XX0011; documentos PUR-004; correo sintético de pasajero.
- Pasos: Buscar y seleccionar itinerario. → Completar adulto/menor y emergencia. → Revisar cotización y saldo. → Pagar con billetera y confirmar. → Revisar confirmación e historial tras recarga.
- Esperado: Cumplir el escenario «Comprar ida/regreso PRIMERA_CLASE, 2 pasajeros, intl» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Compra E4TBZK; 4 tiquetes PRIMERA_CLASE; débito exacto 1220000.00 COP.
- Estado: **PASS**. Defecto: —.
- Evidencia: [PUR-004-confirmed.png](evidence/PUR-004-confirmed.png)

### PUR-005 — Comprar ida ECONOMICA, 3 pasajeros, checkin

- Módulo / rol: Compras / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: XX0012; documentos PUR-005; correo sintético de pasajero.
- Pasos: Buscar y seleccionar itinerario. → Completar adulto/menor y emergencia. → Revisar cotización y saldo. → Pagar con billetera y confirmar. → Revisar confirmación e historial tras recarga.
- Esperado: Cumplir el escenario «Comprar ida ECONOMICA, 3 pasajeros, checkin» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Compra A7VD0B; 3 tiquetes ECONOMICA; débito exacto 360000.00 COP.
- Estado: **PASS**. Defecto: —.
- Evidencia: [PUR-005-confirmed.png](evidence/PUR-005-confirmed.png)

### PUR-006 — Compra Bogotá–Cali para dos pasajeros persiste en historial

- Módulo / rol: Compras / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Compra realizada con formulario, revisión y confirmación en qa-purchases. → Reabrir historial y comprobar localizador y dos tiquetes.
- Esperado: Cumplir el escenario «Compra Bogotá–Cali para dos pasajeros persiste en historial» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Compra P24JGA de 200.000 COP y dos tiquetes de económica persistentes; el primer script esperaba una etiqueta de historial demasiado estricta.
- Estado: **PASS**. Defecto: —.
- Evidencia: [PUR-006-confirmed.png](evidence/PUR-006-confirmed.png)

### PUR-007 — Comprar ida ECONOMICA, 1 pasajeros, noAlternative

- Módulo / rol: Compras / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: XX0015; documentos PUR-007; correo sintético de pasajero.
- Pasos: Buscar y seleccionar itinerario. → Completar adulto/menor y emergencia. → Revisar cotización y saldo. → Pagar con billetera y confirmar. → Revisar confirmación e historial tras recarga.
- Esperado: Cumplir el escenario «Comprar ida ECONOMICA, 1 pasajeros, noAlternative» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Compra E1OL89; 1 tiquetes ECONOMICA; débito exacto 90000.00 COP.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PUR-008 — Comprar ida/regreso ECONOMICA, 1 pasajeros, roundCancel

- Módulo / rol: Compras / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: XX0016/XX0017; documentos PUR-008; correo sintético de pasajero.
- Pasos: Buscar y seleccionar itinerario. → Completar adulto/menor y emergencia. → Revisar cotización y saldo. → Pagar con billetera y confirmar. → Revisar confirmación e historial tras recarga.
- Esperado: Cumplir el escenario «Comprar ida/regreso ECONOMICA, 1 pasajeros, roundCancel» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Compra S08HWU; 2 tiquetes ECONOMICA; débito exacto 255000.00 COP.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PUR-009 — Saldo insuficiente no permite compra

- Módulo / rol: Compras / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Buscar vuelo internacional de primera clase, un pasajero. → Revisar cotización e intentar pagar.
- Esperado: Cumplir el escenario «Saldo insuficiente no permite compra» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Saldo insuficiente no permite compra.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PUR-010 — Comprar ida/regreso ECONOMICA, 1 pasajeros, reschedule

- Módulo / rol: Compras / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: XX0018/XX0019; documentos PUR-010; correo sintético de pasajero.
- Pasos: Buscar y seleccionar itinerario. → Completar adulto/menor y emergencia. → Revisar cotización y saldo. → Pagar con billetera y confirmar. → Revisar confirmación e historial tras recarga.
- Esperado: Cumplir el escenario «Comprar ida/regreso ECONOMICA, 1 pasajeros, reschedule» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Compra MVCP2P; 2 tiquetes ECONOMICA; débito exacto 185000.00 COP.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### CNV-001 — Cancelar confirmación de compra no debita reserva

- Módulo / rol: Conversión de reservas / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: En reserva de ida pulsar Comprar ahora. → Leer cotización y saldo. → Volver sin confirmar.
- Esperado: Cumplir el escenario «Cancelar confirmación de compra no debita reserva» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Cancelar confirmación de compra no debita reserva.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### CNV-002 — Convertir reserva en compra sin duplicar consumo de cupos

- Módulo / rol: Conversión de reservas / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Comprar ahora sobre la reserva RES-001. → Confirmar importe y saldo. → Comprobar compra, estado de reserva y cupos.
- Esperado: Cumplir el escenario «Convertir reserva en compra sin duplicar consumo de cupos» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Conversión confirmada MAYNS3; débito 100.000 COP; cupos no consumidos dos veces.
- Estado: **PASS**. Defecto: —.
- Evidencia: [CNV-002-converted.png](evidence/CNV-002-converted.png)

### EDT-001 — Editar horario/tarifa con razón y llegada recalculada

- Módulo / rol: Edición de vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Editar XX0008. → Comprobar ruta visible y motivo obligatorio. → Cambiar hora a 13:30 y tarifa primera a 165000. → Revisar y confirmar modificación.
- Esperado: Cumplir el escenario «Editar horario/tarifa con razón y llegada recalculada» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Ruta visible y llegada 14:25 recalculada; cambio persistente de horario/tarifa.
- Estado: **PASS**. Defecto: —.
- Evidencia: [EDT-001-rescheduled.png](evidence/EDT-001-rescheduled.png)

### EDT-002 — Reprogramación que hace incompatible ida/regreso

- Módulo / rol: Edición de vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Editar XX0018, con compra MVCP2P y regreso anterior. → Mover salida después del regreso. → Confirmar y registrar afectación para comprador.
- Esperado: Cumplir el escenario «Reprogramación que hace incompatible ida/regreso» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Reprogramación que hace incompatible ida/regreso.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### EDT-003 — Reprogramación incompatible aparece como resolución pendiente

- Módulo / rol: Edición de vuelos / CLIENTE afectado.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir Cancelaciones. → Localizar MVCP2P reprogramada. → Leer explicación de incompatibilidad.
- Esperado: Cumplir el escenario «Reprogramación incompatible aparece como resolución pendiente» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Reprogramación incompatible aparece como resolución pendiente.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### HIS-001 — Filtrar historial poblado por localizador en móvil

- Módulo / rol: Historial de viajes / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir la pantalla indicada. → Ejecutar interacción real. → Comprobar resultado visible.
- Esperado: Cumplir el escenario «Filtrar historial poblado por localizador en móvil» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Filtrar historial poblado por localizador en móvil.
- Estado: **PASS**. Defecto: —.
- Evidencia: [HIS-001-mobile.png](evidence/HIS-001-mobile.png)

### MSG-001 — Crear conversación con administración

- Módulo / rol: Mensajería / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pantalla mediante navegador real. → Ejecutar escenario y verificar resultado visible.
- Esperado: Cumplir el escenario «Crear conversación con administración» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Crear conversación con administración.
- Estado: **PASS**. Defecto: —.
- Evidencia: [MSG-001-created.png](evidence/MSG-001-created.png)

### MSG-002 — Mensaje adicional persiste en el mismo hilo

- Módulo / rol: Mensajería / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pantalla real. → Realizar acción indicada. → Comprobar resultado y persistencia.
- Esperado: Cumplir el escenario «Mensaje adicional persiste en el mismo hilo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Mensaje enviado mediante UI en la ejecución anterior y comprobado tras recargar.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### MSG-003 — Responder conversación del cliente y filtrar respondidas

- Módulo / rol: Mensajería / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pantalla real. → Realizar acción indicada. → Comprobar resultado y persistencia.
- Esperado: Cumplir el escenario «Responder conversación del cliente y filtrar respondidas» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Responder conversación del cliente y filtrar respondidas.
- Estado: **PASS**. Defecto: —.
- Evidencia: [MSG-003-replied.png](evidence/MSG-003-replied.png)

### MSG-004 — Leer respuesta administrativa persistida

- Módulo / rol: Mensajería / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pantalla real. → Realizar acción indicada. → Comprobar resultado y persistencia.
- Esperado: Cumplir el escenario «Leer respuesta administrativa persistida» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Leer respuesta administrativa persistida.
- Estado: **PASS**. Defecto: —.
- Evidencia: [MSG-004-customer-response.png](evidence/MSG-004-customer-response.png)

### MSG-005 — Otra cuenta no ve conversación privada del comprador

- Módulo / rol: Mensajería / CLIENTE B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pantalla real. → Realizar acción indicada. → Comprobar resultado y persistencia.
- Esperado: Cumplir el escenario «Otra cuenta no ve conversación privada del comprador» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Otra cuenta no ve conversación privada del comprador.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VIS-001 — Inicio, marca, destinos e imágenes

- Módulo / rol: Navegación pública / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Inicio, marca, destinos e imágenes» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Inicio e imágenes visibles sin valores internos ni enlaces rotos.
- Estado: **PASS**. Defecto: —.
- Evidencia: [VIS-001-home-desktop.png](evidence/VIS-001-home-desktop.png)

### VIS-002 — Enlaces, atrás/adelante y recarga

- Módulo / rol: Navegación pública / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Enlaces, atrás/adelante y recarga» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Enlaces, atrás/adelante y recarga.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VIS-003 — Anuncios futuros y navegación de noticia a vuelos

- Módulo / rol: Noticias / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos sintéticos XX0007/XX0009
- Pasos: Navegar y usar controles públicos de la aplicación.
- Esperado: Cumplir el escenario «Anuncios futuros y navegación de noticia a vuelos» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Anuncios futuros y navegación de noticia a vuelos.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### EXT-001 — Entrega externa en bandeja y adjuntos del proveedor

- Módulo / rol: Notificaciones por correo / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Entrega externa en bandeja y adjuntos del proveedor.
- Real: Se usó exclusivamente backend de consola por restricción del encargo; no hay evidencia de entrega externa.
- Estado: **BLOCKED**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### MAIL-001 — Verifica tu correo

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 2 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### MAIL-002 — Código de verificación para retiro

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 2 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### MAIL-003 — Tu tiquete

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 21 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### MAIL-004 — Acceso seguro al check-in

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 3 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### MAIL-005 — Vuelo actualizado

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 5 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### MAIL-006 — El horario de tu vuelo cambió

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 1 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### MAIL-007 — Gestiona la cancelación

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 4 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### MAIL-008 — Pasabordo

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 3 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### MAIL-009 — Tiquete reubicado

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 2 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### MAIL-010 — Cancelación resuelta

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 4 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### MAIL-011 — Restablece tu contraseña

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 1 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### MAIL-012 — Nueva respuesta de soporte

- Módulo / rol: Notificaciones por correo / Destinatario sintético.
- Precondiciones: Operaciones E2E previas; worker y correo por consola.
- Entrada: Destinatarios sintéticos .invalid y cuentas locales de prueba.
- Pasos: Realizar operación mediante la interfaz (casos comerciales asociados). → Inspeccionar mensaje real procesado en consola local. → Comprobar asunto, contenido legible y ausencia de lenguaje académico.
- Esperado: Mensaje procesado, legible y coherente con la operación; sin envío externo.
- Real: 1 mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: correcta
- Estado: **PASS**. Defecto: —.
- Evidencia: [MAIL-summary.json](evidence/MAIL-summary.json)

### PDF-001 — Descargar PDF real del pasabordo invitado

- Módulo / rol: Pasabordos / Pasajero sin cuenta.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Pulsar Descargar pasabordo. → Guardar documento y comprobar contenido PDF.
- Esperado: Cumplir el escenario «Descargar PDF real del pasabordo invitado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: PDF descargado; inspección visual se registra por separado.
- Estado: **PASS**. Defecto: —.
- Evidencia: [PDF-001-guest.pdf](evidence/PDF-001-guest.pdf)

### PDF-002 — Descargar PDF autenticado tras check-in grupal

- Módulo / rol: Pasabordos / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Descargar primer pasabordo y guardar PDF.
- Esperado: Cumplir el escenario «Descargar PDF autenticado tras check-in grupal» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Descargar PDF autenticado tras check-in grupal.
- Estado: **PASS**. Defecto: —.
- Evidencia: [PDF-002-authenticated.pdf](evidence/PDF-002-authenticated.pdf)

### PDF-003 — Inspección visual y coherencia de datos del PDF descargado

- Módulo / rol: Pasabordos / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Inspección visual y coherencia de datos del PDF descargado.
- Real: PDF autenticado e invitado legibles: pasajero, vuelo XX0012, ruta, fechas, clase, silla, localizador y tiquete coinciden con la interfaz.
- Estado: **PASS**. Defecto: —.
- Evidencia: [PDF-002-authenticated-render.png](evidence/PDF-002-authenticated-render.png)

### PDF-004 — Identidad visual y etiquetas profesionales del pasabordo

- Módulo / rol: Pasabordos / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Identidad visual y etiquetas profesionales del pasabordo.
- Real: Documento sin identidad Alas; muestra ECONOMICA y America/Bogota como valores técnicos. Legibilidad y datos comerciales correctos.
- Estado: **FAIL**. Defecto: DEF-003.
- Evidencia: [PDF-002-authenticated-render.png](evidence/PDF-002-authenticated-render.png)

### PRO-001 — Rechazar teléfono de nueve dígitos

- Módulo / rol: Perfil / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir Mi cuenta y Editar perfil. → Modificar campos indicados y guardar.
- Esperado: Cumplir el escenario «Rechazar teléfono de nueve dígitos» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar teléfono de nueve dígitos.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PRO-002 — Rechazar nacimiento futuro

- Módulo / rol: Perfil / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir Mi cuenta y Editar perfil. → Modificar campos indicados y guardar.
- Esperado: Cumplir el escenario «Rechazar nacimiento futuro» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar nacimiento futuro.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PRO-003 — Completar perfil existente con geografía e imagen

- Módulo / rol: Perfil / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir Mi cuenta y Editar perfil. → Modificar campos indicados y guardar.
- Esperado: Cumplir el escenario «Completar perfil existente con geografía e imagen» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Teléfono, lugar e imagen persisten tras recarga.
- Estado: **PASS**. Defecto: —.
- Evidencia: [PRO-003-saved.png](evidence/PRO-003-saved.png)

### PRO-004 — Activar y desactivar suscripción a noticias

- Módulo / rol: Perfil / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir Mi cuenta y Editar perfil. → Modificar campos indicados y guardar.
- Esperado: Cumplir el escenario «Activar y desactivar suscripción a noticias» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Activar y desactivar suscripción a noticias.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PRM-001 — Rechazar precio promocional superior a tarifa base

- Módulo / rol: Promociones / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Ingresar precio 111000 frente a base 110000. → Crear promoción.
- Esperado: Cumplir el escenario «Rechazar precio promocional superior a tarifa base» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar precio promocional superior a tarifa base.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PRM-002 — Rechazar fin de promoción pasado

- Módulo / rol: Promociones / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Ingresar precio 80000 y fin pasado. → Crear promoción.
- Esperado: Cumplir el escenario «Rechazar fin de promoción pasado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar fin de promoción pasado.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PRM-003 — Crear promoción activa de económica

- Módulo / rol: Promociones / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Precio 80000, inicio inmediato, fin antes de salida. → Confirmar y revisar noticia pública.
- Esperado: Cumplir el escenario «Crear promoción activa de económica» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Promoción vigente creada y anunciada con precio de 80.000 COP.
- Estado: **PASS**. Defecto: —.
- Evidencia: [PRM-003-created.png](evidence/PRM-003-created.png)

### ROOT-001 — Login ROOT y ausencia de chatbot/billetera

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Login ROOT y ausencia de chatbot/billetera» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Login ROOT y ausencia de chatbot/billetera.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-002 — Alta exige campos y valida teléfono y nombres

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Alta exige campos y valida teléfono y nombres» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Alta exige campos y valida teléfono y nombres.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-003 — Crear administrador y buscarlo

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Crear administrador y buscarlo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Administrador 11 creado y encontrado en listado.
- Estado: **PASS**. Defecto: —.
- Evidencia: [ROOT-003-created.png](evidence/ROOT-003-created.png)

### ROOT-004 — Editar teléfono y comprobar detalle tras recarga

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Editar teléfono a 3011234567. → Recargar listado y reabrir detalle.
- Esperado: Cumplir el escenario «Editar teléfono y comprobar detalle tras recarga» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Editar teléfono y comprobar detalle tras recarga.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-005 — Desactivar administrador

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Desactivar administrador» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Desactivar administrador.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-006 — Cuenta desactivada no inicia sesión

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Cuenta desactivada no inicia sesión» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Cuenta desactivada no inicia sesión.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-007 — Administrador reactivado permite login

- Módulo / rol: ROOT y administradores / ADMINISTRADOR creado.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Después de reactivar, iniciar sesión con la contraseña vigente tras gestión de credenciales. → Verificar rol operativo.
- Esperado: Cumplir el escenario «Administrador reactivado permite login» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Administrador reactivado permite login.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-008 — Cambiar contraseña del administrador creado

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Cambiar contraseña del administrador creado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Cambiar contraseña del administrador creado.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-009 — Nombres inválidos y correo duplicado rechazados

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Enviar nombres sin letras. → Corregir nombres y enviar correo ya registrado.
- Esperado: Cumplir el escenario «Nombres inválidos y correo duplicado rechazados» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Nombres inválidos y correo duplicado rechazados.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-010 — Filtrar listado de administradores activos

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pantalla real. → Realizar acción indicada. → Comprobar resultado y persistencia.
- Esperado: Cumplir el escenario «Filtrar listado de administradores activos» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Filtrar listado de administradores activos.
- Estado: **PASS**. Defecto: —.
- Evidencia: [ROOT-010-filter.png](evidence/ROOT-010-filter.png)

### ROOT-011 — Cambiar contraseña propia y restaurar credencial inicial

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir seguridad de mi cuenta. → Cambiar contraseña e iniciar sesión con la nueva. → Restaurar contraseña inicial por la misma interfaz. → Comprobar login con credencial inicial.
- Esperado: Cumplir el escenario «Cambiar contraseña propia y restaurar credencial inicial» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Cambio propio revoca sesión; login nuevo correcto; credencial inicial ROOT restaurada y probada.
- Estado: **PASS**. Defecto: —.
- Evidencia: [ROOT-011-password-restored.png](evidence/ROOT-011-password-restored.png)

### ROOT-R1 — Rechazar navegación comercial /vuelos

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Rechazar navegación comercial /vuelos» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar navegación comercial /vuelos.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-R2 — Rechazar navegación comercial /catalogo

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Rechazar navegación comercial /catalogo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar navegación comercial /catalogo.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-R3 — Rechazar navegación comercial /billetera

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Rechazar navegación comercial /billetera» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar navegación comercial /billetera.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-R4 — Rechazar navegación comercial /mis-viajes

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Rechazar navegación comercial /mis-viajes» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar navegación comercial /mis-viajes.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-R5 — Rechazar navegación comercial /mensajes

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Rechazar navegación comercial /mensajes» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar navegación comercial /mensajes.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-R6 — Rechazar navegación comercial /check-in

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Rechazar navegación comercial /check-in» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar navegación comercial /check-in.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ROOT-R7 — Rechazar navegación comercial /recomendaciones

- Módulo / rol: ROOT y administradores / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Iniciar sesión ROOT. → Operar desde Administradores. → Comprobar resultados visibles y persistencia.
- Esperado: Cumplir el escenario «Rechazar navegación comercial /recomendaciones» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar navegación comercial /recomendaciones.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REC-001 — Recomendaciones según historial con precio y navegación

- Módulo / rol: Recomendaciones / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pantalla mediante navegador real. → Ejecutar escenario y verificar resultado visible.
- Esperado: Cumplir el escenario «Recomendaciones según historial con precio y navegación» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Recomendaciones según historial con precio y navegación.
- Estado: **PASS**. Defecto: —.
- Evidencia: [REC-001-history.png](evidence/REC-001-history.png)

### REC-002 — Recomendaciones sin compras y estado vacío comprensible

- Módulo / rol: Recomendaciones / CLIENTE B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pantalla real. → Realizar acción indicada. → Comprobar resultado y persistencia.
- Esperado: Cumplir el escenario «Recomendaciones sin compras y estado vacío comprensible» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Alas
Vuelos
Noticias
Recomendaciones
Check-in
Mis viajes
Billetera
Mensajes
Mi cuenta
CLIENTE
Cerrar sesión
Recomendaciones para usted

Opciones de viaje generadas a partir de tu historial de búsquedas y compras, o de las ofertas vigentes más recientes.

XX0007
Basado en tus búsquedas hacia Pereira
Bogotá → Pereira

Fecha: 2026-12-12 · Hora: 09:00

Costo por persona
$ 100.000 COP
Ver detalle y comprar
XX0012
Saliendo desde tu ciudad frecuente (Bogotá)
Bogotá → Medellín

Fecha: 2026-12-07 · Hora: 23:30

Costo por persona
$ 120.000 COP
Ver detalle y comprar
XX0014
Saliendo desde tu ciudad frecuente (Bogotá)
Bogotá → Cali

Fecha: 2026-12-13 · Hora: 12:00

Costo por persona
$ 115.000 COP
Ver detalle y comprar
XX0010
Saliendo desde tu ciudad frecuente (Bogotá)
Bogotá → Madrid

Fecha: 2026-12-17 · Hora: 20:00

Costo por persona
$ 200.000 COP
Ver detalle y comprar
XX0018
Saliendo desde tu ciuda
- Estado: **PASS**. Defecto: —.
- Evidencia: [REC-002-no-purchases.png](evidence/REC-002-no-purchases.png)

### REF-001 — Reembolso de ida E1OL89

- Módulo / rol: Reembolsos de aerolínea / CLIENTE afectado.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Importe pagado esperado 90000 COP.
- Pasos: Abrir resolución. → Revisar pasajeros, segmentos e importe. → Solicitar reembolso y confirmar. → Verificar abono exacto y persistencia.
- Esperado: Cumplir el escenario «Reembolso de ida E1OL89» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Reembolso 90000 COP exacto; tiquetes de ida y resolución persistente; no se permite repetir desde UI.
- Estado: **PASS**. Defecto: —.
- Evidencia: [REF-001-refunded.png](evidence/REF-001-refunded.png)

### REF-002 — Reembolso ida/regreso S08HWU

- Módulo / rol: Reembolsos de aerolínea / CLIENTE afectado.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Importe pagado esperado 255000 COP.
- Pasos: Abrir resolución. → Revisar pasajeros, segmentos e importe. → Solicitar reembolso y confirmar. → Verificar abono exacto y persistencia.
- Esperado: Cumplir el escenario «Reembolso ida/regreso S08HWU» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Reembolso 255000 COP exacto; dos segmentos incluidos y resolución persistente; no se permite repetir desde UI.
- Estado: **PASS**. Defecto: —.
- Evidencia: [REF-002-refunded.png](evidence/REF-002-refunded.png)

### REF-003 — Reembolso de ida DX2A30

- Módulo / rol: Reembolsos de aerolínea / CLIENTE afectado.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Importe pagado esperado 160000 COP.
- Pasos: Abrir resolución. → Revisar pasajeros, segmentos e importe. → Solicitar reembolso y confirmar. → Verificar abono exacto y persistencia.
- Esperado: Cumplir el escenario «Reembolso de ida DX2A30» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Reembolso 160000 COP exacto; tiquetes de ida y resolución persistente; no se permite repetir desde UI.
- Estado: **PASS**. Defecto: —.
- Evidencia: [REF-003-refunded.png](evidence/REF-003-refunded.png)

### AUTH-001 — Iniciar sesión antes de verificar

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Iniciar sesión antes de verificar» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Iniciar sesión antes de verificar.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### AUTH-002 — Restringir billetera antes de verificar

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Restringir billetera antes de verificar» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Restringir billetera antes de verificar.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### AUTH-003 — Logout restringe historial privado

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Logout restringe historial privado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Logout restringe historial privado.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-001 — Rechazar campos obligatorios vacíos

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Rechazar campos obligatorios vacíos» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Campos obligatorios señalados.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-002 — Abrir política desde consentimiento

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Abrir política desde consentimiento» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Política legible; referencia Ley 1581, versión 1.0 y contacto de Alas.
- Estado: **PASS**. Defecto: —.
- Evidencia: [REG-002-policy.png](evidence/REG-002-policy.png)

### REG-003 — Seleccionar lugar de nacimiento y catálogos

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Seleccionar lugar de nacimiento y catálogos» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: País, división, ciudad, documento y género seleccionados mediante interfaz.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-004 — Alternar visibilidad de contraseña

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Alternar visibilidad de contraseña» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Alternar visibilidad de contraseña.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-005 — Exigir consentimiento explícito

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Exigir consentimiento explícito» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Exigir consentimiento explícito.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-006 — Validación negativa reg-email invalido

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Validación negativa reg-email invalido» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Validación negativa reg-email invalido.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-007 — Validación negativa reg-bdate-display 01/01/2030

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Validación negativa reg-bdate-display 01/01/2030» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Validación negativa reg-bdate-display 01/01/2030.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-008 — Validación negativa reg-bdate-display 01/01/2015

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Validación negativa reg-bdate-display 01/01/2015» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Validación negativa reg-bdate-display 01/01/2015.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-009 — Validación negativa reg-bdate-display 01/01/1890

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Validación negativa reg-bdate-display 01/01/1890» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Validación negativa reg-bdate-display 01/01/1890.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-010 — Validación negativa reg-phone 300123456

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Validación negativa reg-phone 300123456» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Validación negativa reg-phone 300123456.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-011 — Validación negativa reg-pass-confirm credencial inválida

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Validación negativa reg-pass-confirm credencial inválida» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Validación negativa reg-pass-confirm credencial inválida.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-012 — Validación negativa reg-pass credencial inválida

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Validación negativa reg-pass credencial inválida» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Validación negativa reg-pass credencial inválida.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-013 — Restringir once dígitos y símbolos en teléfono

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Restringir once dígitos y símbolos en teléfono» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: El control restringe entrada a diez dígitos ASCII; no prueba rechazo API.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-014 — Rechazar correo ya registrado

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Rechazar correo ya registrado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar correo ya registrado.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-015 — Registrar cliente con imagen y teléfono válido

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Registrar cliente con imagen y teléfono válido» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Cuenta creada; interfaz solicita verificación sin afirmar entrega externa.
- Estado: **PASS**. Defecto: —.
- Evidencia: [REG-015-created.png](evidence/REG-015-created.png)

### REG-016 — Solicitar reenvío de verificación

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Solicitar reenvío de verificación» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Solicitud presenta respuesta neutral o espera de cuota, sin excepción.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-017 — Verificar desde mensaje local con sesión activa

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Verificar desde mensaje local con sesión activa» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Enlace real de consola usado en navegador; sesión reconoce verificación.
- Estado: **PASS**. Defecto: —.
- Evidencia: [REG-017-verified.png](evidence/REG-017-verified.png)

### REG-018 — Rechazar enlace ya consumido

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Rechazar enlace ya consumido» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar enlace ya consumido.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-019 — Enlace inválido ofrece reenvío

- Módulo / rol: Registro y verificación / Visitante/CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir /registro. → Completar/variar datos sintéticos y pulsar Crear mi cuenta.
- Esperado: Cumplir el escenario «Enlace inválido ofrece reenvío» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Enlace inválido ofrece reenvío.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### REG-020 — Crear segundo cliente y verificar antes de iniciar sesión

- Módulo / rol: Registro y verificación / Visitante.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Cliente sintético B, documento QA20261207B.
- Pasos: Completar registro con correo B y datos sintéticos. → Aceptar política y registrar. → Abrir enlace real del worker sin sesión autenticada. → Iniciar sesión después de verificar.
- Esperado: Cumplir el escenario «Crear segundo cliente y verificar antes de iniciar sesión» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Segundo cliente creado en UI, correo local consumido antes del login y cuenta verificada visible.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### TIME-003 — Enlace de verificación vencido

- Módulo / rol: Registro y verificación / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Enlace de verificación vencido.
- Real: No se dispuso de un enlace realmente vencido; los enlaces inválidos y usados sí se probaron.
- Estado: **BLOCKED**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PEND-002 — Agotar capacidad completa y comprobar rechazo desde otra sesión

- Módulo / rol: Reservas / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Agotar capacidad completa y comprobar rechazo desde otra sesión.
- Real: No se agotaron todas las sillas de los vuelos sintéticos.
- Estado: **NOT EXECUTED**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### RES-001 — Reservar ida ECONOMICA, 1 pasajeros, out

- Módulo / rol: Reservas / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos XX0007; documentos sintéticos RES-001; adulto y menor si grupo.
- Pasos: Buscar itinerario en formulario. → Seleccionar ida y regreso explícitos. → Completar viajeros y contacto. → Revisar cotización. → Apartar y comprobar historial.
- Esperado: Cumplir el escenario «Reservar ida ECONOMICA, 1 pasajeros, out» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Reserva 1 confirmada mediante interfaz y visible tras recarga de historial; UNICO, ECONOMICA, 1 viajeros. Sin débito de billetera. Se corrigió la espera del script al texto real de confirmación.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RES-001-confirmation.png](evidence/RES-001-confirmation.png)

### RES-002 — Reservar ida PRIMERA_CLASE, 2 pasajeros, out2

- Módulo / rol: Reservas / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos XX0008; documentos sintéticos RES-002; adulto y menor si grupo.
- Pasos: Buscar itinerario en formulario. → Seleccionar ida y regreso explícitos. → Completar viajeros y contacto. → Revisar cotización. → Apartar y comprobar historial.
- Esperado: Cumplir el escenario «Reservar ida PRIMERA_CLASE, 2 pasajeros, out2» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Reserva 2 confirmada mediante interfaz y visible tras recarga de historial; UNICO, PRIMERA_CLASE, 2 viajeros. Sin débito de billetera. Se corrigió la espera del script al texto real de confirmación.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RES-002-confirmation.png](evidence/RES-002-confirmation.png)

### RES-003 — Reservar ida/regreso ECONOMICA, 1 pasajeros, out

- Módulo / rol: Reservas / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos XX0007/XX0009; documentos sintéticos RES-003; adulto y menor si grupo.
- Pasos: Buscar itinerario en formulario. → Seleccionar ida y regreso explícitos. → Completar viajeros y contacto. → Revisar cotización. → Apartar y comprobar historial.
- Esperado: Cumplir el escenario «Reservar ida/regreso ECONOMICA, 1 pasajeros, out» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Reserva 3 confirmada mediante interfaz y visible tras recarga de historial; COMPLETO, ECONOMICA, 1 viajeros. Sin débito de billetera. Se corrigió la espera del script al texto real de confirmación.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RES-003-confirmation.png](evidence/RES-003-confirmation.png)

### RES-004 — Reservar ida/regreso PRIMERA_CLASE, 2 pasajeros, out2

- Módulo / rol: Reservas / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos XX0008/XX0009; documentos sintéticos RES-004; adulto y menor si grupo.
- Pasos: Buscar itinerario en formulario. → Seleccionar ida y regreso explícitos. → Completar viajeros y contacto. → Revisar cotización. → Apartar y comprobar historial.
- Esperado: Cumplir el escenario «Reservar ida/regreso PRIMERA_CLASE, 2 pasajeros, out2» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Reserva 6, COMPLETO, 2 viajeros; vigencia 2026-12-08T20:31:01.514690Z; sin débito.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RES-004-round-first.png](evidence/RES-004-round-first.png)

### RES-005 — Reservar ida ECONOMICA, 1 pasajeros, intl

- Módulo / rol: Reservas / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos XX0010; documentos sintéticos RES-005; adulto y menor si grupo.
- Pasos: Buscar itinerario en formulario. → Seleccionar ida y regreso explícitos. → Completar viajeros y contacto. → Revisar cotización. → Apartar y comprobar historial.
- Esperado: Cumplir el escenario «Reservar ida ECONOMICA, 1 pasajeros, intl» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Reserva 4 confirmada mediante interfaz y visible tras recarga de historial; UNICO, ECONOMICA, 1 viajeros. Sin débito de billetera. Se corrigió la espera del script al texto real de confirmación.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RES-005-confirmation.png](evidence/RES-005-confirmation.png)

### RES-006 — Reservar ida ECONOMICA, 1 pasajeros, cancel

- Módulo / rol: Reservas / CLIENTE existente.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Vuelos XX0013; documentos sintéticos RES-006; adulto y menor si grupo.
- Pasos: Buscar itinerario en formulario. → Seleccionar ida y regreso explícitos. → Completar viajeros y contacto. → Revisar cotización. → Apartar y comprobar historial.
- Esperado: Cumplir el escenario «Reservar ida ECONOMICA, 1 pasajeros, cancel» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Reserva 5 confirmada mediante interfaz y visible tras recarga de historial; UNICO, ECONOMICA, 1 viajeros. Sin débito de billetera. Se corrigió la espera del script al texto real de confirmación.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RES-006-confirmation.png](evidence/RES-006-confirmation.png)

### TIME-001 — Vencimiento natural de reserva y liberación posterior

- Módulo / rol: Reservas / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Vencimiento natural de reserva y liberación posterior.
- Real: Reserva creada hoy; requiere esperar su vigencia natural de 24 horas. No se alteró el reloj ni la base.
- Estado: **BLOCKED**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PEND-004 — Safari, Firefox y dispositivo físico

- Módulo / rol: Responsive / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Safari, Firefox y dispositivo físico.
- Real: Solo Chromium headless con viewports 1440, 768 y 390.
- Estado: **NOT EXECUTED**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### RSP-ADMINISTRADOR-1440 — Pantallas principales a 1440 px

- Módulo / rol: Responsive / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /vuelos, /mensajes, /perfil
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /vuelos, /mensajes, /perfil.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-ADMINISTRADOR-1440.png](evidence/RSP-ADMINISTRADOR-1440.png)

### RSP-ADMINISTRADOR-390 — Pantallas principales a 390 px

- Módulo / rol: Responsive / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /vuelos, /mensajes, /perfil
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /vuelos, /mensajes, /perfil.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-ADMINISTRADOR-390.png](evidence/RSP-ADMINISTRADOR-390.png)

### RSP-ADMINISTRADOR-768 — Pantallas principales a 768 px

- Módulo / rol: Responsive / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /vuelos, /mensajes, /perfil
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /vuelos, /mensajes, /perfil.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-ADMINISTRADOR-768.png](evidence/RSP-ADMINISTRADOR-768.png)

### RSP-CLIENTE-1440 — Pantallas principales a 1440 px

- Módulo / rol: Responsive / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /perfil, /billetera, /mis-viajes, /mensajes
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /perfil, /billetera, /mis-viajes, /mensajes.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-CLIENTE-1440.png](evidence/RSP-CLIENTE-1440.png)

### RSP-CLIENTE-390 — Pantallas principales a 390 px

- Módulo / rol: Responsive / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /perfil, /billetera, /mis-viajes, /mensajes
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /perfil, /billetera, /mis-viajes, /mensajes.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-CLIENTE-390.png](evidence/RSP-CLIENTE-390.png)

### RSP-CLIENTE-768 — Pantallas principales a 768 px

- Módulo / rol: Responsive / CLIENTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /perfil, /billetera, /mis-viajes, /mensajes
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /perfil, /billetera, /mis-viajes, /mensajes.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-CLIENTE-768.png](evidence/RSP-CLIENTE-768.png)

### RSP-ROOT-1440 — Pantallas principales a 1440 px

- Módulo / rol: Responsive / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /administradores, /perfil
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /administradores, /perfil.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-ROOT-1440.png](evidence/RSP-ROOT-1440.png)

### RSP-ROOT-390 — Pantallas principales a 390 px

- Módulo / rol: Responsive / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /administradores, /perfil
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /administradores, /perfil.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-ROOT-390.png](evidence/RSP-ROOT-390.png)

### RSP-ROOT-768 — Pantallas principales a 768 px

- Módulo / rol: Responsive / ROOT.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /administradores, /perfil
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /administradores, /perfil.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-ROOT-768.png](evidence/RSP-ROOT-768.png)

### RSP-VISITANTE-1440 — Pantallas principales a 1440 px

- Módulo / rol: Responsive / VISITANTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /, /registro, /vuelos, /noticias
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /, /registro, /vuelos, /noticias.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-VISITANTE-1440.png](evidence/RSP-VISITANTE-1440.png)

### RSP-VISITANTE-390 — Pantallas principales a 390 px

- Módulo / rol: Responsive / VISITANTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /, /registro, /vuelos, /noticias
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /, /registro, /vuelos, /noticias.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-VISITANTE-390.png](evidence/RSP-VISITANTE-390.png)

### RSP-VISITANTE-768 — Pantallas principales a 768 px

- Módulo / rol: Responsive / VISITANTE.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: /, /registro, /vuelos, /noticias
- Pasos: Ajustar viewport. → Recorrer pantallas principales. → Comprobar desbordamiento, valores visibles y controles.
- Esperado: Pantallas sin desbordamiento horizontal global ni datos inválidos; navegación y controles utilizables.
- Real: Sin overflow global ni valores inválidos en /, /registro, /vuelos, /noticias.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RSP-VISITANTE-768.png](evidence/RSP-VISITANTE-768.png)

### TIME-002 — OTP vencido por transcurso natural del plazo

- Módulo / rol: Retiros / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: OTP vencido por transcurso natural del plazo.
- Real: No se completó la espera y un nuevo intento con OTP efectivamente vencido.
- Estado: **BLOCKED**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WDR-001 — Sin destino no se solicita OTP

- Módulo / rol: Retiros / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pestaña Retirar dinero. → Introducir datos de retiro por la interfaz.
- Esperado: Cumplir el escenario «Sin destino no se solicita OTP» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Sin destino no se solicita OTP.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WDR-002 — Rechazar retiro superior al saldo

- Módulo / rol: Retiros / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pestaña Retirar dinero. → Introducir datos de retiro por la interfaz.
- Esperado: Cumplir el escenario «Rechazar retiro superior al saldo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar retiro superior al saldo.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WDR-003 — Rechazar monto no positivo

- Módulo / rol: Retiros / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pestaña Retirar dinero. → Introducir datos de retiro por la interfaz.
- Esperado: Cumplir el escenario «Rechazar monto no positivo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar monto no positivo.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WDR-004 — Solicitar OTP al correo de consola local

- Módulo / rol: Retiros / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pestaña Retirar dinero. → Introducir datos de retiro por la interfaz.
- Esperado: Cumplir el escenario «Solicitar OTP al correo de consola local» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Solicitud aceptada; control de código habilitado.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WDR-005 — Código obligatorio antes de ejecutar retiro

- Módulo / rol: Retiros / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Seleccionar tarjeta y solicitar OTP. → Leer mensaje de consola local sin guardar código. → Completar y confirmar retiro.
- Esperado: Cumplir el escenario «Código obligatorio antes de ejecutar retiro» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Código obligatorio antes de ejecutar retiro.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WDR-006 — Código incorrecto rechazado

- Módulo / rol: Retiros / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Seleccionar tarjeta y solicitar OTP. → Leer mensaje de consola local sin guardar código. → Completar y confirmar retiro.
- Esperado: Cumplir el escenario «Código incorrecto rechazado» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Código incorrecto rechazado.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WDR-007 — Cancelar confirmación no debita

- Módulo / rol: Retiros / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Seleccionar tarjeta y solicitar OTP. → Leer mensaje de consola local sin guardar código. → Completar y confirmar retiro.
- Esperado: Cumplir el escenario «Cancelar confirmación no debita» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Cancelar confirmación no debita.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### WDR-008 — Completar retiro con OTP real de consola

- Módulo / rol: Retiros / CLIENTE nuevo.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Seleccionar tarjeta y solicitar OTP. → Leer mensaje de consola local sin guardar código. → Completar y confirmar retiro.
- Esperado: Cumplir el escenario «Completar retiro con OTP real de consola» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Retiro de 1000 COP, saldo y movimiento persistentes; código consumido deja de estar disponible en la interfaz.
- Estado: **PASS**. Defecto: —.
- Evidencia: [WDR-008-withdrawn.png](evidence/WDR-008-withdrawn.png)

### REL-001 — Aceptar alternativa compatible sin nuevo cargo

- Módulo / rol: Reubicaciones / CLIENTE afectado.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir resolución P24JGA. → Elegir XX0014 para todo el grupo. → Confirmar reubicación. → Revisar nuevos tiquetes y saldo.
- Esperado: Cumplir el escenario «Aceptar alternativa compatible sin nuevo cargo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Grupo de dos reubicado a XX0014, misma clase y saldo; decisión persistente sin controles duplicados.
- Estado: **PASS**. Defecto: —.
- Evidencia: [REL-001-relocated.png](evidence/REL-001-relocated.png)

### RTE-001 — Impedir ruta con origen y destino iguales

- Módulo / rol: Rutas / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir pantalla real. → Realizar acción indicada. → Comprobar resultado y persistencia.
- Esperado: Cumplir el escenario «Impedir ruta con origen y destino iguales» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: La ciudad de origen se excluye de las opciones de destino; no se puede enviar una ruta consigo misma.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### RTE-002 — Rechazar ruta duplicada

- Módulo / rol: Rutas / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir Catálogo de Rutas. → Completar y enviar formulario con ciudades y duración indicadas.
- Esperado: Cumplir el escenario «Rechazar ruta duplicada» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar ruta duplicada.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### RTE-003 — Rechazar duración no positiva

- Módulo / rol: Rutas / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir Catálogo de Rutas. → Completar y enviar formulario con ciudades y duración indicadas.
- Esperado: Cumplir el escenario «Rechazar duración no positiva» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar duración no positiva.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### RTE-004 — Crear conexión nacional elegible

- Módulo / rol: Rutas / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir Catálogo de Rutas. → Completar y enviar formulario con ciudades y duración indicadas.
- Esperado: Cumplir el escenario «Crear conexión nacional elegible» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Crear conexión nacional elegible.
- Estado: **PASS**. Defecto: —.
- Evidencia: [RTE-004-created.png](evidence/RTE-004-created.png)

### RTE-005 — Desactivar y reactivar ruta sin operaciones

- Módulo / rol: Rutas / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir Catálogo de Rutas. → Completar y enviar formulario con ciudades y duración indicadas.
- Esperado: Cumplir el escenario «Desactivar y reactivar ruta sin operaciones» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Cambios de estado reflejados en la fila de la ruta.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### RTE-006 — Editar duración y persistencia de ruta nueva

- Módulo / rol: Rutas / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Localizar Barranquilla–Cali. → Editar duración a 95. → Guardar y recargar.
- Esperado: Cumplir el escenario «Editar duración y persistencia de ruta nueva» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Editar duración y persistencia de ruta nueva.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VAL-001 — Rechazar nombre_contacto inválido en grupo

- Módulo / rol: Validación de pasajeros / CLIENTE verificado B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Grupo sintético VAL, sin transacción financiera.
- Pasos: Completar adulto y menor válidos. → Alterar un campo del segundo pasajero. → Continuar a revisión y comprobar error específico.
- Esperado: Cumplir el escenario «Rechazar nombre_contacto inválido en grupo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar nombre_contacto inválido en grupo.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VAL-002 — Rechazar telefono_contacto inválido en grupo

- Módulo / rol: Validación de pasajeros / CLIENTE verificado B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Grupo sintético VAL, sin transacción financiera.
- Pasos: Completar adulto y menor válidos. → Alterar un campo del segundo pasajero. → Continuar a revisión y comprobar error específico.
- Esperado: Cumplir el escenario «Rechazar telefono_contacto inválido en grupo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar telefono_contacto inválido en grupo.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VAL-003 — Rechazar nombres inválido en grupo

- Módulo / rol: Validación de pasajeros / CLIENTE verificado B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Grupo sintético VAL, sin transacción financiera.
- Pasos: Completar adulto y menor válidos. → Alterar un campo del segundo pasajero. → Continuar a revisión y comprobar error específico.
- Esperado: Cumplir el escenario «Rechazar nombres inválido en grupo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar nombres inválido en grupo.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VAL-004 — Rechazar fecha_nacimiento inválido en grupo

- Módulo / rol: Validación de pasajeros / CLIENTE verificado B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Grupo sintético VAL, sin transacción financiera.
- Pasos: Completar adulto y menor válidos. → Alterar un campo del segundo pasajero. → Continuar a revisión y comprobar error específico.
- Esperado: Cumplir el escenario «Rechazar fecha_nacimiento inválido en grupo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar fecha_nacimiento inválido en grupo.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VAL-005 — Rechazar fecha_nacimiento inválido en grupo

- Módulo / rol: Validación de pasajeros / CLIENTE verificado B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Grupo sintético VAL, sin transacción financiera.
- Pasos: Completar adulto y menor válidos. → Alterar un campo del segundo pasajero. → Continuar a revisión y comprobar error específico.
- Esperado: Cumplir el escenario «Rechazar fecha_nacimiento inválido en grupo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar fecha_nacimiento inválido en grupo.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VAL-006 — Rechazar documento inválido en grupo

- Módulo / rol: Validación de pasajeros / CLIENTE verificado B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Grupo sintético VAL, sin transacción financiera.
- Pasos: Completar adulto y menor válidos. → Alterar un campo del segundo pasajero. → Continuar a revisión y comprobar error específico.
- Esperado: Cumplir el escenario «Rechazar documento inválido en grupo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar documento inválido en grupo.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VAL-007 — Rechazar correo inválido en grupo

- Módulo / rol: Validación de pasajeros / CLIENTE verificado B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Grupo sintético VAL, sin transacción financiera.
- Pasos: Completar adulto y menor válidos. → Alterar un campo del segundo pasajero. → Continuar a revisión y comprobar error específico.
- Esperado: Cumplir el escenario «Rechazar correo inválido en grupo» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar correo inválido en grupo.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VAL-008 — Exigir adulto acompañante

- Módulo / rol: Validación de pasajeros / CLIENTE verificado B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Completar grupo con dos menores. → Continuar a revisión.
- Esperado: Cumplir el escenario «Exigir adulto acompañante» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Exigir adulto acompañante.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VAL-009 — Rechazar documentos duplicados normalizados

- Módulo / rol: Validación de pasajeros / CLIENTE verificado B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Completar dos viajeros. → Asignar mismo tipo y números equivalentes ASCII/ancho completo. → Continuar a revisión.
- Esperado: Cumplir el escenario «Rechazar documentos duplicados normalizados» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Rechazar documentos duplicados normalizados.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### VAL-010 — Selector limita grupo entre uno y cinco pasajeros

- Módulo / rol: Validación de pasajeros / CLIENTE verificado B.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Inspeccionar opciones reales de Cantidad de Pasajeros.
- Esperado: Cumplir el escenario «Selector limita grupo entre uno y cinco pasajeros» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Selector limita grupo entre uno y cinco pasajeros.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### ADM-004 — Programación exige datos obligatorios

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Abrir programación. → Guardar formulario vacío.
- Esperado: Cumplir el escenario «Programación exige datos obligatorios» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Programación exige datos obligatorios.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-001 — Programar Bogotá → Pereira, out

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-12 09:00; económica 100000; primera 150000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Bogotá → Pereira, out» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0007; capacidad 150, llegada 2026-12-12 09:55:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: [FLT-001-created.png](evidence/FLT-001-created.png)

### FLT-002 — Programar Bogotá → Pereira, out2

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-12 12:00; económica 110000; primera 160000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Bogotá → Pereira, out2» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0008; capacidad 150, llegada 2026-12-12 12:55:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-003 — Programar Pereira → Bogotá, return

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-14 16:00; económica 105000; primera 155000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Pereira → Bogotá, return» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0009; capacidad 150, llegada 2026-12-14 16:55:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-004 — Programar Bogotá → Madrid, intl

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-17 20:00; económica 200000; primera 300000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Bogotá → Madrid, intl» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0010; capacidad 250, llegada 2026-12-18 11:50:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-005 — Programar Madrid → Bogotá, intlReturn

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-21 18:00; económica 210000; primera 310000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Madrid → Bogotá, intlReturn» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0011; capacidad 250, llegada 2026-12-21 22:20:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-006 — Programar Bogotá → Medellín, checkin

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-07 23:30; económica 120000; primera 180000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Bogotá → Medellín, checkin» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0012; capacidad 150, llegada 2026-12-08 00:20:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-007 — Programar Bogotá → Cali, cancel

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-13 10:00; económica 100000; primera 150000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Bogotá → Cali, cancel» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0013; capacidad 150, llegada 2026-12-13 11:00:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-008 — Programar Bogotá → Cali, replacement

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-13 12:00; económica 115000; primera 160000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Bogotá → Cali, replacement» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0014; capacidad 150, llegada 2026-12-13 13:00:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-009 — Programar Pasto → Bogotá, noAlternative

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-16 09:00; económica 90000; primera 140000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Pasto → Bogotá, noAlternative» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0015; capacidad 150, llegada 2026-12-16 10:25:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-010 — Programar Bogotá → Cartagena, roundCancel

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-15 11:00; económica 130000; primera 180000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Bogotá → Cartagena, roundCancel» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0016; capacidad 150, llegada 2026-12-15 12:25:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-011 — Programar Cartagena → Bogotá, roundReturn

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-17 12:00; económica 125000; primera 175000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Cartagena → Bogotá, roundReturn» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0017; capacidad 150, llegada 2026-12-17 13:25:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-012 — Programar Bogotá → Medellín, reschedule

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-15 16:00; económica 90000; primera 135000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Bogotá → Medellín, reschedule» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0018; capacidad 150, llegada 2026-12-15 16:50:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-013 — Programar Medellín → Bogotá, rescheduleReturn

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: 2026-12-16 18:00; económica 95000; primera 140000.
- Pasos: Abrir programación. → Seleccionar tipo y ciudades. → Ingresar salida y tarifas. → Guardar y revisar fila y llegada.
- Esperado: Cumplir el escenario «Programar Medellín → Bogotá, rescheduleReturn» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Creado XX0019; capacidad 150, llegada 2026-12-16 18:50:00.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### FLT-NEG1 — Rechazar salida pasada y tarifa inválida

- Módulo / rol: Vuelos / ADMINISTRADOR.
- Precondiciones: Aplicación local, PostgreSQL y datos sintéticos.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: Seleccionar ruta Bogotá–Pereira. → Completar fecha pasada y tarifas no positivas. → Intentar guardar.
- Esperado: Cumplir el escenario «Rechazar salida pasada y tarifa inválida» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Validación impide programar datos pasados/no positivos.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### CMP-001 — Confirmar realización de vuelo pasado elegible

- Módulo / rol: Vuelos realizados / ADMINISTRADOR.
- Precondiciones: Vuelo histórico de seed XX0001 con salida pasada y estado Programado; sin cambiar fecha/hora del sistema.
- Entrada: Datos sintéticos QA-20261207.
- Pasos: En XX0001 pulsar Confirmar realizado. → Confirmar diálogo. → Comprobar estado Realizado.
- Esperado: Cumplir el escenario «Confirmar realización de vuelo pasado elegible» con validación visible, sin operaciones o resultados adicionales inesperados.
- Real: Comprobación visible y aserciones del guion superadas para: Confirmar realización de vuelo pasado elegible.
- Estado: **PASS**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.

### PEND-005 — Consultar tiquetes de un vuelo con pasajeros después de completar vuelo

- Módulo / rol: Vuelos realizados / CLIENTE.
- Precondiciones: Entorno local descrito en el informe.
- Entrada: Datos sintéticos; sin manipular reloj ni registros persistidos.
- Pasos: Ejecutar escenario cuando se disponga de sus precondiciones.
- Esperado: Consultar tiquetes de un vuelo con pasajeros después de completar vuelo.
- Real: Se completó vuelo histórico elegible; no se esperó la salida/llegada de los vuelos nuevos con pasajeros.
- Estado: **NOT EXECUTED**. Defecto: —.
- Evidencia: Registro estructurado en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json); guiones en [verification](../design/verification/). Sin captura individual conservada.


## Regresión focalizada posterior — DEF-002 y DEF-003

Base de esta corrección: `be8b607`, rama `main`, 7 de diciembre de 2026 (America/Bogota). **24 casos planificados, 23 ejecutados y PASS, 0 FAIL, 1 BLOCKED**. No son una repetición de los 226 casos históricos ni alteran sus totales. Quince escenarios de navegador con backend real, siete documentos de operaciones reales y un escenario aislado de texto largo. El caso vencido permanece bloqueado.

Precondiciones comunes: entorno local Docker/PostgreSQL/Vite, cuentas y pasajeros sintéticos, correo de consola. Datos: XX0020 Bogotá–Pereira y XX0021 Bogotá–Madrid, con salida 23:45 local; compras CWJ610 (invitados), L0IYE7 (grupo), M7PIWC (primera) y GS7CNJ (internacional). Enlaces y credenciales no se publican. Los scripts conservan datos de ejecución en `/tmp`; no deben repetirse compras indiscriminadamente ni usarse después de vencer los vuelos.

Pasos y expectativas específicos: el escenario de cada fila indica la acción y el resultado esperado; consultar las aserciones en [boarding-regression.cjs](../design/verification/boarding-regression.cjs), [recheck](../design/verification/boarding-navigation-recheck.cjs), [followup](../design/verification/boarding-followup.cjs) e [inspección PDF](../design/verification/boarding-inspect.py). Todos los campos normalizados (rol, módulo, precondiciones, entrada, pasos, esperado, real, estado, defecto y evidencia) están en [FUNCTIONAL_RESULTS.json](FUNCTIONAL_RESULTS.json), con `phase=targeted-boarding-guest`.

El ensayo de carreras pausa con CDP la entrega de respuestas **reales** de GET, cambio de silla y check-in. El servidor ejecuta las operaciones normalmente; no se inventan cuerpos ni estados HTTP. Se cambia de token, se libera la respuesta anterior y se comprueba que el acceso vigente conserva exclusivamente su tiquete. Un fallo inicial del arnés exigía cero peticiones para ROOT; se corrigió la expectativa a denegación efectiva HTTP 403/redirección, preservando las restricciones existentes. No se modificó autorización para lograr el resultado.

| Caso | Escenario | Estado | Resultado real | Evidencia |
|---|---|---|---|---|
| GUEST-R01 | Enlace válido en pestaña nueva (GST-003) | **PASS** | UI y respuesta real comprobadas. | Guion y registro JSON |
| GUEST-R02 | Enlace en /check-in ya montado sin refrescar (GST-007) | **PASS** | Comprobación mediante UI y respuestas reales superada. | [archivo](evidence/boarding-guest-same-tab.png) |
| GUEST-R03 | Sesión de otro cliente mantiene acceso exclusivamente invitado (GST-006) | **PASS** | Comprobación mediante UI y respuestas reales superada. | [archivo](evidence/boarding-guest-authenticated.png) |
| GUEST-R04 | Otro enlace reemplaza el acceso anterior | **PASS** | Comprobación mediante UI y respuestas reales superada. | Guion y registro JSON |
| GUEST-R05 | Token inválido no expone tiquetes | **PASS** | Comprobación mediante UI y respuestas reales superada. | Guion y registro JSON |
| GUEST-R06 | Cambios rápidos con respuesta real anterior retenida | **PASS** | Comprobación mediante UI y respuestas reales superada. | Guion y registro JSON |
| GUEST-R07 | Silla actualizada, check-in y PDF invitado (PDF-001) | **PASS** | Silla autorizada actual: 26; PDF real descargado. | [archivo](evidence/boarding-domestic-guest.pdf) |
| GUEST-R08 | Check-in autenticado de grupo, primera e internacional (CHK-002/PDF-002) | **PASS** | Grupo de dos, primera clase e internacional confirmados; tres PDF descargados por UI. | [archivo](evidence/boarding-international.pdf) |
| GUEST-R09 | ROOT no obtiene tiquetes y conserva redirección administrativa | **PASS** | Redirección a administradores; sin tiquetes; consultas de check-in observadas rechazadas con HTTP 403. | Guion y registro JSON |
| GUEST-R10 | Cambio de silla tardío no restaura el contexto invitado anterior | **PASS** | Comprobación mediante UI y respuestas reales superada. | Guion y registro JSON |
| GUEST-R11 | Respuesta tardía de check-in no carga datos del acceso anterior (GST-005) | **PASS** | Comprobación mediante UI y respuestas reales superada. | Guion y registro JSON |
| GUEST-R12 | Token inválido dentro de sesión cliente no cae al listado propio | **PASS** | Comprobación mediante UI y respuestas reales superada. | Guion y registro JSON |
| GUEST-R13 | Historial del navegador captura un token diferente | **PASS** | Comprobación mediante UI y respuestas reales superada. | Guion y registro JSON |
| GUEST-R14 | Confirmación invitada y correo con renderer actualizado | **PASS** | Menor invitado confirmado por UI; notificación de pasabordo generada con el worker recargado. | Guion y registro JSON |
| GUEST-R15 | Token vencido por caducidad natural | **BLOCKED** | Los vuelos de prueba aún no han salido. No se alteró reloj, vigencia ni datos para simular caducidad; token inválido y propiedad sí probados. | Guion y registro JSON |
| GUEST-R16 | Fragmento directo y navegación atrás/adelante mantienen el acceso capturado | **PASS** | Comprobación mediante UI y respuestas reales superada. | Guion y registro JSON |
| PDF-R01 | boarding-domestic-authenticated.pdf | **PASS** | Una página 200×90 mm; marca embebida; doce campos comparados con datos reales de compra/vuelo y silla actual; sin valores técnicos ni texto fuera de página. | [archivo](evidence/boarding-domestic-authenticated.pdf) |
| PDF-R02 | boarding-domestic-first.pdf | **PASS** | Una página 200×90 mm; marca embebida; doce campos comparados con datos reales de compra/vuelo y silla actual; sin valores técnicos ni texto fuera de página. | [archivo](evidence/boarding-domestic-first.pdf) |
| PDF-R03 | boarding-international.pdf | **PASS** | Una página 200×90 mm; marca embebida; doce campos comparados con datos reales de compra/vuelo y silla actual; sin valores técnicos ni texto fuera de página. | [archivo](evidence/boarding-international.pdf) |
| PDF-R04 | boarding-domestic-guest.pdf | **PASS** | Una página 200×90 mm; marca embebida; doce campos comparados con datos reales de compra/vuelo y silla actual; sin valores técnicos ni texto fuera de página. | [archivo](evidence/boarding-domestic-guest.pdf) |
| PDF-R05 | boarding-domestic-minor.pdf | **PASS** | Una página 200×90 mm; marca embebida; doce campos comparados con datos reales de compra/vuelo y silla actual; sin valores técnicos ni texto fuera de página. | [archivo](evidence/boarding-domestic-minor.pdf) |
| PDF-R06 | boarding-authenticated-guest.pdf | **PASS** | Una página 200×90 mm; marca embebida; doce campos comparados con datos reales de compra/vuelo y silla actual; sin valores técnicos ni texto fuera de página. | [archivo](evidence/boarding-authenticated-guest.pdf) |
| PDF-R07 | boarding-email.pdf | **PASS** | Una página 200×90 mm; marca embebida; doce campos comparados con datos reales de compra/vuelo y silla actual; sin valores técnicos ni texto fuera de página. | [archivo](evidence/boarding-email.pdf) |
| PDF-R08 | Nombres y ciudades largos con acentos y llegada al día siguiente | **PASS** | Fixture aislado renderizado e inspeccionado: información completa y legible, una página, sin recortes. No es una descarga de compra persistida. | [archivo](evidence/boarding-long.png) |

Equivalencias repetidas: GST-003→GUEST-R01; GST-005→GUEST-R11/R14; GST-006→GUEST-R03; GST-007→GUEST-R02; CHK-002→GUEST-R08; PDF-001/002→GUEST-R07/R08 y PDF-R01–07. El PDF del invitado abierto dentro de otra sesión contiene la misma información que el obtenido sin sesión. ROOT se redirige a administradores; las consultas observadas son denegadas, sin mostrar tiquetes.


## Regresión focalizada de cabinas y códigos de silla

**24 planificados / 24 ejecutados / 24 PASS / 0 FAIL / 0 BLOCKED / 0 NOT EXECUTED.** Fase `targeted-cabin-seat-map`; no modifica los totales históricos de las fases anteriores. Precondiciones, entrada, pasos y esperado están completos en los resultados JSON y el [informe de cabinas](CABIN_SEAT_MAP_REGRESSION.md). Chromium y PostgreSQL reales; CAB-023 comprueba la utilidad frontend con inventarios de API y CAB-024 compara el adjunto real de consola.

| Caso | Escenario | Estado | Resultado | Evidencia |
|---|---|---|---|---|
| CAB-001 | Abrir mapa nacional desde un tiquete existente | PASS | Comprobado mediante interfaz y respuestas reales. | [archivo](evidence/cabin-domestic.png) |
| CAB-002 | Primera nacional 2-2, 25 sillas y fila parcial 7A | PASS | Comprobado mediante interfaz y respuestas reales. | Registro y guion focalizado |
| CAB-003 | Económica nacional 3-3, 125 sillas y última 28E | PASS | Comprobado mediante interfaz y respuestas reales. | [archivo](evidence/cabin-domestic-economy.png) |
| CAB-004 | 150 posiciones nacionales únicas, sin sillas inventadas | PASS | Comprobado mediante interfaz y respuestas reales. | Registro y guion focalizado |
| CAB-005 | Abrir mapa internacional con fuselaje ancho y dos pasillos | PASS | Comprobado mediante interfaz y respuestas reales. | [archivo](evidence/cabin-international.png) |
| CAB-006 | Primera internacional 2-2-2 y 50 posiciones | PASS | Comprobado mediante interfaz y respuestas reales. | Registro y guion focalizado |
| CAB-007 | Económica internacional 3-3-3 y 200 posiciones | PASS | Comprobado mediante interfaz y respuestas reales. | [archivo](evidence/cabin-international-economy.png) |
| CAB-008 | 250 posiciones internacionales únicas | PASS | Comprobado mediante interfaz y respuestas reales. | Registro y guion focalizado |
| CAB-009 | Silla actual y sillas del grupo identificadas y deshabilitadas | PASS | Comprobado mediante interfaz y respuestas reales. | Registro y guion focalizado |
| CAB-010 | Ocupadas deshabilitadas y cupo retenido sin silla numerada | PASS | Ocupadas no seleccionables y reserva real retiene un cupo sin silla asignada. Estado numerado RESERVADA cubierto adicionalmente en pruebas aisladas; no se inventaron sillas para la reserva. | Registro y guion focalizado |
| CAB-011 | Otra clase no seleccionable | PASS | Comprobado mediante interfaz y respuestas reales. | Registro y guion focalizado |
| CAB-012 | Cambio autenticado domestic con PK real y código coherente | PASS | 18C → 8B; petición por PK 3277, código devuelto por backend y confirmado en UI. | Registro y guion focalizado |
| CAB-013 | Cambio autenticado international con PK real y código coherente | PASS | 25B → 10A; petición por PK 3451, código devuelto por backend y confirmado en UI. | Registro y guion focalizado |
| CAB-014 | Invitado cambia solo su silla y conserva código autorizado | PASS | Invitado autorizado: silla 8C, petición con PK 3278. | Registro y guion focalizado |
| CAB-015 | Historial muestra los códigos devueltos por backend | PASS | Historial persistente: 8B y 10A | [archivo](evidence/cabin-updated-history.png) |
| CAB-016 | Check-in autenticado muestra la misma silla vigente | PASS | Comprobado mediante interfaz y respuestas reales. | Registro y guion focalizado |
| CAB-017 | PDF reales tras cambios de silla, nacional/internacional/invitado | PASS | Tres PDF descargados; comparación de texto e inspección visual se añaden en CAB-022. | [archivo](evidence/cabin-domestic-boarding.pdf) |
| CAB-018 | Un cambio voluntario consumido impide otro | PASS | Comprobado mediante interfaz y respuestas reales. | Registro y guion focalizado |
| CAB-019 | Check-in confirmado bloquea cambios posteriores | PASS | Comprobado mediante interfaz y respuestas reales. | Registro y guion focalizado |
| CAB-020 | Ambas cabinas utilizables a 1440, 768 y 390 px | PASS | Nacional 1440,768,390; internacional 1440,768,390; sin overflow global, botones ≥44×48 px, etiquetas completas y última fila accesible. Scroll lateral limitado al mapa. También se verificaron ambas cabinas incrustadas en check-in con compras anteriores a los tres anchos. | [archivo](evidence/cabin-international-mobile.png) |
| CAB-021 | Compatibilidad con compra previa y números/PK conservados | PASS | Compra anterior J4N0F8: mismos tiquetes, PK y números; nuevo código calculado sin recrear inventario. | Registro y guion focalizado |
| CAB-022 | PDF nacional, internacional e invitado: código vigente y marca preservada | PASS | Tres PDF reales de una página 200×90 mm: SILLA 8B, 10A y 8C respectivamente; código igual a mapa, confirmación, historial y check-in. PNG renderizados para inspección visual. | [archivo](evidence/cabin-international-boarding.png) |
| CAB-023 | Posiciones estables y rechazo explícito de inventario inconsistente | PASS | Utilidad frontend real acepta inventario de ambas API en orden inverso y estados distintos; rechaza sillas faltantes, códigos/PK duplicados, clase/fila/letra inválida, prefijo cero y estado desconocido. Sin cálculo alternativo de identidad. | Registro y guion focalizado |
| CAB-024 | Primera clase: descarga y adjunto real comparten código y contenido | PASS | Check-in por UI; PDF descargado y adjunto real de consola equivalentes: silla 3F, marca Alas y una página. Sin correo externo. | [archivo](evidence/cabin-first-boarding.pdf) |
