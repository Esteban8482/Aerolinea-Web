// Targeted fixtures, created exclusively through the existing local UI.
const q = require('./qa-helpers.cjs')
const file = '/tmp/alas-boarding-regression.json'
const data = q.fs.existsSync(file) ? JSON.parse(q.fs.readFileSync(file)) : { flights: {}, purchases: {} }
const persist = () => q.fs.writeFileSync(file, JSON.stringify(data))
;(async () => {
  const { browser, page } = await q.launch()
  try {
    await q.login(page, 'ADMINISTRADOR')
    for (const [key, destination, economy, first] of [['domestic', 'Pereira', 20000, 30000], ['international', 'Madrid', 50000, 75000]]) {
      if (data.flights[key]) continue
      await page.goto(q.base + '/vuelos')
      await page.getByRole('button', { name: '+ Programar nuevo vuelo', exact: true }).click()
      await page.locator('#create-tipo').selectOption(key === 'international' ? 'INTERNACIONAL' : 'NACIONAL')
      await page.locator('#create-origen').selectOption({ label: 'Bogotá (CO)' })
      await page.locator('#create-destino').selectOption({ label: destination + (destination === 'Madrid' ? ' (ES)' : ' (CO)') })
      await page.locator('#create-fecha').fill(new Date().toLocaleDateString('en-CA', { timeZone: 'America/Bogota' }))
      await page.locator('#create-hora').fill('23:45')
      await page.locator('#create-costo-eco').fill(String(economy))
      await page.locator('#create-costo-prim').fill(String(first))
      const response = page.waitForResponse(r => r.url().endsWith('/api/v1/flights/') && r.request().method() === 'POST')
      await page.getByRole('button', { name: 'Guardar y programar vuelo', exact: true }).click()
      const result = await response
      q.assert.equal(result.status(), 201)
      data.flights[key] = await result.json()
      persist()
      console.log('Created fixture flight', key, data.flights[key].codigo_vuelo)
    }
    await q.login(page)
    for (const [key, flightKey, cabin, count] of [['domestic', 'domestic', 'ECONOMICA', 2], ['normalGroup', 'domestic', 'ECONOMICA', 2], ['first', 'domestic', 'PRIMERA_CLASE', 1], ['international', 'international', 'ECONOMICA', 1]]) {
      if (data.purchases[key]) continue
      await q.openBooking(page, data.flights[flightKey], null, cabin, count)
      await q.passengers(page, count, 'BOARD-' + key + '-', count > 1, 'qa.boarding.' + key + '@example.invalid')
      await page.getByRole('button', { name: 'Continuar a revisión', exact: true }).click()
      await page.getByText('Revisa tu itinerario', { exact: true }).waitFor()
      await page.getByRole('button', { name: /Pagar .*billetera/ }).click()
      const waiting = page.waitForResponse(r => r.url().endsWith('/sales/purchases/') && r.request().method() === 'POST')
      await page.getByRole('dialog').getByRole('button', { name: 'Confirmar compra', exact: true }).click()
      const response = await waiting
      q.assert.equal(response.status(), 201)
      data.purchases[key] = await response.json()
      persist()
      await page.getByRole('heading', { name: 'Confirmación de Operación', exact: true }).waitFor()
      console.log('Created fixture purchase', key, data.purchases[key].localizador)
    }
  } finally { await browser.close() }
})().catch(error => { console.error(error.message); process.exitCode = 1 })
