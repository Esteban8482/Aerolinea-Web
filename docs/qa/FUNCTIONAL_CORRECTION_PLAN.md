# Plan de corrección funcional

## Estado posterior a la corrección autorizada sobre be8b607

- **DEF-002: RESUELTO.** Navegación reactiva, limpieza segura de URL y descarte de respuestas anteriores comprobados por GUEST-R01–14/R16. El vencimiento natural GUEST-R15 sigue BLOCKED, sin afirmar una verificación no ejecutada.
- **DEF-003: RESUELTO.** Marca Alas, composición horizontal, etiquetas y horarios profesionales; PDF-R01–08 y pruebas automatizadas aprobadas.
- **DEF-001: PENDIENTE, sin modificaciones.** Fuera del alcance aprobado de esta corrección.

Regresión focalizada: 24 planificados, 23 PASS, 0 FAIL, 1 BLOCKED; 59 pruebas backend PASS, Ruff y build PASS. [Informe actualizado](FUNCTIONAL_ACCEPTANCE_REPORT.md) y [matriz](FUNCTIONAL_TEST_MATRIX.md).

Los paquetes y reproducciones siguientes se conservan como **plan histórico**. Las partes relativas a DEF-002/003 ya fueron implementadas y verificadas por el encargo posterior; no se proponen otra vez. No se ejecutó el paquete de filtros de DEF-001 ni una nueva regresión general de 226 casos. No se amplía el backlog.

---

## Plan histórico original


Base: commit `381965731613ae7d6e63c843a5aab061d34f67e6`, auditoría local del 7 de diciembre de 2026. Propuesta para revisión separada: **ninguna corrección funcional fue implementada**. Evidencias y estados en la [matriz](FUNCTIONAL_TEST_MATRIX.md).

## Registro consolidado

### DEF-001 — P2: búsqueda sin filtro de precio ni ordenamiento

- Caso: SEA-007. Rol: visitante o cliente. Pantalla: `/vuelos`.
- Precondición: vuelos futuros disponibles.
- Reproducción: abrir búsqueda pública; seleccionar origen, destino y fecha con resultados; buscar controles de precio mínimo, máximo y ordenamiento.
- Esperado: poder limitar y ordenar resultados conforme al alcance solicitado.
- Real: no se muestran esos controles. La búsqueda por ruta, fecha, cantidad y clase sí funciona.
- Evidencia: [búsqueda pública](evidence/SEA-007-failure.png). El sufijo `failure` identifica la captura del caso de aceptación, no un error de ejecución del servidor.
- Impacto: aceptación de búsqueda incompleta; no impide realizar una compra con los filtros disponibles.
- Propuesta mínima: exponer los controles previstos y conectarlos al mecanismo existente; mantener parámetros al navegar y ofrecer restablecimiento coherente. Verificar contrato disponible antes de implementar; no se prescribe ampliarlo sin necesidad.

### DEF-002 — P2: activación del enlace invitado en la misma pestaña

- Caso: GST-007. Rol: visitante.
- Precondición: enlace válido de tiquete invitado generado por la aplicación y `/check-in` ya abierto en la pestaña.
- Reproducción: navegar a `/check-in`; abrir en esa misma pestaña el enlace recibido, cuya diferencia es el fragmento de URL; observar pantalla; refrescar.
- Esperado: cargar inmediatamente el único tiquete autorizado por el enlace.
- Real: el fragmento cambia pero continúa el formulario inicial. Al refrescar se muestra el tiquete. Abrir desde una pestaña nueva funciona (GST-003); la propiedad del tiquete sí se respetó (GST-006).
- Evidencias: [antes de refrescar](evidence/GST-007-same-tab.png), [después](evidence/GST-007-after-reload.png). Las capturas no muestran el token de la URL.
- Impacto: atasco en una variante de navegación; no es una exposición de datos observada.
- Propuesta mínima: actualizar el estado de acceso invitado cuando cambie el fragmento en la ruta ya montada, usando el flujo existente. Esta es una propuesta de corrección; la auditoría constató el comportamiento, sin diagnóstico adicional del código.

### DEF-003 — P3: presentación del pasabordo

- Caso: PDF-004. Roles: cliente e invitado.
- Reproducción: confirmar check-in, descargar PDF y abrirlo.
- Esperado: documento coherente con Alas y etiquetas comprensibles para el pasajero.
- Real: documento legible con datos correctos, pero sin identidad Alas y con `ECONOMICA` y `America/Bogota` como etiquetas técnicas.
- Evidencias: [PDF autenticado](evidence/PDF-002-authenticated.pdf), [vista renderizada](evidence/PDF-002-authenticated-render.png), [PDF invitado](evidence/PDF-001-guest.pdf).
- Impacto: presentación y consistencia, sin defecto observado en identidad del viajero, ruta, silla o descarga.
- Propuesta mínima: reutilizar marca existente, traducir clase y presentar fecha/hora con zona comprensible; mantener la información necesaria. No añadir QR, servicios externos ni un nuevo sistema de documentos.

## Priorización y paquetes

No se observaron bloqueos P0/P1, resultados financieros incorrectos o fallos de autorización en los casos ejecutados. No se crean paquetes ficticios para esas categorías. Los límites de cobertura no se convierten en defectos del producto.

| Orden | Paquete | Defectos | Dependencias | Aceptación | Regresión |
|---|---|---|---|---|---|
| 1 | Interacción de búsqueda y acceso invitado | DEF-001, DEF-002 | Aprobación del plan; confirmar contrato de búsqueda y reutilizar acceso existente. | Precio mínimo/máximo y ordenamiento operables, resultados coherentes, limpiar restaura estado. El enlace válido carga desde pestaña nueva y desde `/check-in` ya montado sin refrescar, tanto visitante como otra cuenta. Enlace inválido no muestra tiquetes. | SEA-001–008, BOT-014, REC-001; GST-001–007, CHK-002, PDF-001/002. |
| 2 | Presentación del documento | DEF-003 | Reutilizar identidad visual existente y formato actual. | PDF con identidad Alas, clase legible y horario comprensible. Mismos datos, silla, destinatario y alcance de acceso que antes. | PDF-001–004, GST-005/006, CHK-002; comprobar autenticado e invitado. |
| 3 | Regresión final dirigida | Todos | Paquetes anteriores y fixtures vigentes; vuelos dentro de ventana real. | Casos fallidos pasan con evidencia nueva; ningún cargo, devolución o acceso privado inesperado. Actualizar matriz conservando trazabilidad. | Registro→verificación→depósito→compra; reserva→conversión; cancelación→reubicación/reembolso; check-in→PDF; mensajería; ROOT y viewports 1440/768/390. |

## Cobertura adicional antes de aceptación completa

TIME-001–004 y EXT-001 están BLOCKED por precondiciones temporales o restricción de correo externo. PEND-001–006 están NOT EXECUTED. Consultar el motivo individual en la matriz. Estas actividades requieren completar evidencia, no implementar soluciones preventivas ni reabrir auditorías financieras ya aceptadas.

Para una presentación local, preparar cuentas sintéticas verificadas, saldo y vuelos vigentes; mostrar correo desde consola. Reutilizar los fixtures existentes con cuidado: los scripts mutan datos reales locales y no todos son idempotentes. No volver a crear indiscriminadamente compras, reservas o administradores. La prueba de caducidad debe respetar el transcurso real del tiempo o contar con un entorno específico autorizado; no editar la base de la demostración.

El criterio de cierre es resolver los tres defectos aprobados y repetir sus casos, manteniendo explícitos los límites aún no verificados. No se requiere rediseño, cambio de arquitectura, framework, autenticación o reglas de negocio.


## Complemento implementado — cabinas e identidad única

El encargo posterior de cabinas quedó implementado y verificado: nacional 150 (25/125), internacional 250 (50/200), helper autoritativo, API aditiva y consumidores coherentes. **24 casos PASS y 85 pruebas backend PASS**, más Ruff/build/OpenAPI. No se crea un nuevo backlog ni se reabren DEF-002/003. DEF-001 sigue pendiente y fuera de alcance. [Regresión y evidencia](CABIN_SEAT_MAP_REGRESSION.md).
