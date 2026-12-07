// Local verification only: use an isolated synthetic database and the existing Playwright installation.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
;(async () => {
  const browser = await chromium.launch({
    headless: true,
    args: ['--no-sandbox'],
  })
  const page = await browser.newPage()
  const base = 'http://127.0.0.1:5173'
  await page.goto(base)
  const response = await page.request.get(base + '/api/v1/flights/')
  const raw = await response.json()
  const fs = Array.isArray(raw) ? raw : raw.results
  const flight = fs.find((f) => f.codigo_vuelo === 'XX0001')
  const returning = fs.find((f) => f.codigo_vuelo === 'XX0002')
  const second = { ...flight, id: 999, codigo_vuelo: 'XX0999' }
  let requested = []
  await page.route('**/api/v1/flights/search/**', async (route) => {
    const id = new URL(route.request().url()).searchParams.get(
      'selected_outbound_id',
    )
    requested.push(id)
    if (id)
      await new Promise((done) =>
        setTimeout(done, id === String(flight.id) ? 500 : 40),
      )
    await route.fulfill({
      json: {
        tipo_trayecto: 'COMPLETO',
        pasajeros: 1,
        clase: 'ECONOMICA',
        vuelos_ida: [flight, second],
        vuelos_regreso: id
          ? [
              {
                ...returning,
                codigo_vuelo:
                  id === String(flight.id) ? 'OLD-RETURN' : 'CURRENT-RETURN',
              },
            ]
          : [],
      },
    })
  })
  const qs = new URLSearchParams({
    tipo_trayecto: 'COMPLETO',
    fecha_salida: flight.fecha_salida,
    fecha_regreso: returning.fecha_salida,
    pasajeros: '1',
    clase: 'ECONOMICA',
  })
  await page.goto(base + '/vuelos?' + qs)
  await page
    .getByRole('button', { name: 'Seleccionar ida', exact: true })
    .first()
    .click()
  await page
    .getByRole('button', { name: 'Seleccionar ida', exact: true })
    .nth(1)
    .click()
  await page.getByText('CURRENT-RETURN', { exact: true }).first().waitFor()
  await page.waitForTimeout(700)
  assert.equal(await page.getByText('OLD-RETURN', { exact: true }).count(), 0)
  console.log(
    'PASS delayed first outbound response cannot overwrite current return alternatives',
  )
  await page
    .getByRole('button', { name: 'Seleccionar ida', exact: true })
    .first()
    .click()
  await page
    .getByRole('button', { name: 'Limpiar', exact: false })
    .first()
    .click()
  await page.waitForTimeout(700)
  assert.equal(await page.getByText('OLD-RETURN', { exact: true }).count(), 0)
  assert.equal(new URL(page.url()).search, '')
  console.log(
    'PASS clearing pending search discards late response and URL parameters',
  )
  await browser.close()
})().catch((e) => {
  console.error(e)
  process.exit(1)
})
