# Cabinas fijas y consistencia de sillas — regresión focalizada

Fecha: 7 de diciembre de 2026 (America/Bogota). Rama `main`, base `be8b607`, conservando los cambios previos del pasabordo y acceso invitado aún sin commit. **24 escenarios de esta fase PASS, 0 FAIL, 0 BLOCKED, 0 NOT EXECUTED.** Incluyen los 20 CAB solicitados, compatibilidad de datos anteriores, PDF, validación de posiciones y correo. No se repitieron los 226 casos históricos ni toda la regresión anterior.

## Configuraciones y mapeo

| Tipo | Primera clase | Económica | Total | Pasillos |
|---|---|---|---:|---:|
| Nacional | 25; 2-2, A C / D F; filas 1–7 (última: 7A) | 125; 3-3, A B C / D E F; filas 8–28 (última: 28A–28E) | 150 | 1 |
| Internacional | 50; 2-2-2, A C / D G / H K; filas 1–9 (última: 9A/9C) | 200; 3-3-3, A B C / D E G / H J K; filas 10–32 (última: 32A/32B) | 250 | 2 |

`backend/apps/flights/seat_codes.py::seat_code(tipo_vuelo, numero_silla, clase)` es la única fuente de identidad. Nacional: primera usa índice `n-1`, cuatro letras ACDF y fila inicial 1; económica `n-26`, seis letras ABCDEF y fila inicial 8. Internacional: primera `n-1`, seis letras ACDGHK y fila inicial 1; económica `n-51`, nueve letras ABCDEGHJK y fila inicial 10. En cada sección, fila = inicial + división entera; letra = índice módulo ancho. Los límites o clases inconsistentes se rechazan sin adivinar códigos.

Se verificaron los 400 códigos, su unicidad y todos los ejemplos del encargo: límites 25→7A y 26→8A; 50→9C y 51→10A; finales nacionales 150→28E e internacionales 250→32B. El código no depende del estado ni del orden de respuesta y no se persiste.

`SillaSerializer` agrega exclusivamente **`codigo_silla: string` de solo lectura**. Conserva todos los campos existentes, incluida la PK. Sus consumidores anidados de compra, historial y check-in reutilizan el mismo serializer. El mapa público carga la relación de vuelo junto con las sillas para evitar una consulta de vuelo por posición. No se creó endpoint ni se modificó la estructura comercial.

## Presentación e integración

`cabinLayout.ts` centraliza solo la geometría gráfica: bloques, letras, filas y capacidades. Interpreta el código recibido; no calcula otra identidad a partir del número. Comprueba códigos/PK únicos, sección, límites, posiciones parciales y completitud. Ante datos inconsistentes, el mapa muestra un error y no permite seleccionar una posición supuesta.

`CabinSeatMap.tsx` usa botones individuales con código principal, iconos/etiquetas de estado, filas/columnas, nariz redondeada, cabina de pilotos, fuselaje, alas simplificadas y cierre posterior. Primera tiene botones y separación mayores; las filas parciales conservan espacios sin crear botones ficticios. Leyenda: disponible, ocupada, reservada, actual, grupo, otra clase, candidata y espacio extra. Una reserva sin asignación numerada se comunica como cupo retenido.

Se conserva Alas: púrpura, lavanda, tipografía del sistema, radios y diálogos existentes. Solo el diálogo que contiene el mapa amplía su ancho en escritorio. La cabina mantiene botones de al menos 44×48 px; el desplazamiento lateral/vertical queda dentro de su contenedor, con explicación visible y acceso por teclado. No se reducen las sillas internacionales para forzarlas en el ancho móvil.

`SeatManager`, historial y check-in muestran el mismo `codigo_silla`. Se eliminó `formatSeatCode()` y el número interno como etiqueta principal del pasajero. Confirmación, aviso posterior y PDF usan el código autorizado. Las solicitudes continúan enviando `nueva_silla_id`/`seat_id` con PK numérica.

El pasabordo conserva logo, colores, formato 200×90 mm y toda su información. El único cambio de presentación de esta fase en el documento es la silla: llama al helper compartido. Descargas autenticadas, invitadas y adjuntos usan el mismo renderizador.

## Operaciones reales y compatibilidad

Cliente nuevo de la auditoría anterior: compra nacional 5IGAKK y compra internacional 2XFKG1, creadas mediante UI. Cambio nacional **18C→8B**; internacional **25B→10A**. El menor invitado cambió a **8C** mediante su enlace autorizado. En cada cambio se contrastaron PK enviada, código del mapa, confirmación, respuesta de backend y pantalla posterior.

Los tres tiquetes hicieron check-in por UI y se descargaron PDF reales. Se verificaron sus códigos en el texto del PDF y su presentación renderizada. Una compra adicional en primera produjo **3F**: el PDF descargado y el adjunto real de consola tienen el mismo texto y código. Worker reiniciado para cargar el código actualizado, sin modificar su configuración.

Compra anterior J4N0F8: tiquetes, PK de silla y `numero_silla` coinciden con la evidencia anterior; solo se añade su presentación calculada. No se recrearon sillas, renumeraron vuelos ni alteraron asignaciones para acomodar el dibujo. Solo cambiaron las tres asignaciones confirmadas como operaciones de esta regresión.

## Verificaciones técnicas y límites

- **85 pruebas backend PASS**, PostgreSQL de pruebas aislado, ejecución final 35,53 s: `test_seat_codes.py`, `test_cu17_cambiar_silla.py`, `test_iteration03.py` y `test_boarding_pass.py`. Se verifican inventarios completos, ejemplos, serializer, historial, PDF, propiedad, invitado fuera de alcance, ROOT, otra clase/vuelo, ocupada/reservada, check-in, límite y vuelo cancelado/realizado. Sin cambiar esas reglas.
- **Ruff check y format --check PASS** para Python de producto/pruebas modificado; verificadores Python nuevos también revisados. **Build frontend PASS**, con el aviso existente de bundle mayor a 500 kB.
- **OpenAPI `spectacular --validate --fail-on-warn` PASS**. `codigo_silla` aparece como string readOnly en Silla.
- Navegador Chromium real contra Django/PostgreSQL: veinte escenarios obligatorios más compatibilidad. Cabinas recorridas a **1440/768/390 px**, última fila accesible, etiquetas completas, sin overflow horizontal global; seis combinaciones de tipo/ancho, tanto en el diálogo de historial como incrustadas en check-in (doce recorridos de presentación). Inspección visual directa de PNG nacionales, internacionales, móvil, confirmación y PDF. Sin equipos físicos ni otros navegadores.
- No se observó una silla numerada RESERVADA en el inventario de navegador: el flujo real retiene cupos sin número. Su no selección se cubrió además mediante HTTP en PostgreSQL aislado; no se falsificaron estados exitosos en el navegador. Las sillas ocupadas/grupo/otra clase sí se comprobaron en la UI real.
- Correo únicamente consola/memoria, nunca SMTP externo. Los enlaces y credenciales quedan fuera del repositorio. Los vuelos de prueba salen el 7 de diciembre a las 23:45 locales; los scripts no reinician límites y requieren nuevos tiquetes elegibles para volver a ejecutar cambios.

## Archivos y ejecución

Producto: `backend/apps/flights/seat_codes.py`, `flights/serializers.py`, `sales/views.py` (solo carga relacionada), `sales/checkin.py` (solo representación de silla sobre el diseño previo); frontend `CabinSeatMap.tsx`, `cabinLayout.ts`, `cabin-seat-map.css`, `SeatManager.tsx`, `ProfilePage.tsx`, `CheckInPage.tsx`, `types/flight.ts`.

Pruebas: nuevo `sales/tests/test_seat_codes.py` y actualización de expectativas de silla en `test_boarding_pass.py`. Contrato: nota aditiva en [iteracion-03](../backend/iteracion-03.md). QA: estos resultados y los cuatro documentos existentes actualizados sin sustituir historia.

Guiones reutilizan [qa-helpers.cjs](../design/verification/qa-helpers.cjs): [preparación](../design/verification/cabin-prepare.cjs), [interacciones](../design/verification/cabin-regression.cjs), [utilidad frontend](../design/verification/cabin-layout-check.cjs), [PDF](../design/verification/cabin-pdf-check.py) y [correo](../design/verification/cabin-email-check.py). [Comprobación incrustada de check-in](../design/verification/cabin-responsive-followup.cjs). Los verificadores PDF utilizan el PyMuPDF externo ya usado en QA, no una dependencia de producto. Preparar primero el entorno local de Playwright documentado por los guiones previos; ejecutar los `.cjs` con su `NODE_PATH`/`LD_LIBRARY_PATH`. No repetir ciegamente el guion de cambios: consume el cambio voluntario por tiquete.

Sin modelos, migraciones, dependencias, modificaciones Docker/Render, commits, push o despliegue. DEF-001 no recibió cambios. La corrección previa del acceso invitado y el diseño del pasabordo se conservaron. Aplicación local en ejecución.

## Escenarios de esta fase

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
