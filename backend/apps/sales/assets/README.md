# Marca del pasabordo

`alas-logo.png` reproduce el enlace de marca actual de `frontend/src/components/Header.tsx`
y `.site-header__brand` de `frontend/src/styles.css`: avión Lucide Plane, palabra Alas y
punto rosa, sobre el púrpura existente. Captura local a escala 4, sin modificar su apariencia.
No había un archivo independiente de logotipo en el producto.

Se guarda aquí para que `boarding_pdf` funcione sin red y dentro del contexto Docker
`./backend`. Colores reutilizados: `#500099`, `#ff4988`, `#f0e7fa`, `#191524`,
`#625c70` y `#ded5e6`. Tipografía del documento: Helvetica/Helvetica-Bold de ReportLab,
alternativa sans-serif incorporada a la pila de sistema del sitio; no se añade una fuente.
El logotipo conserva el texto y la iconografía renderizados por el frontend existente.

El avión Lucide Plane conserva su licencia ISC en `LUCIDE-LICENSE.txt`.
