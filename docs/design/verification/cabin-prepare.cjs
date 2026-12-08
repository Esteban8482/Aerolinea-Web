const q = require('./qa-helpers.cjs')
const c = JSON.parse(q.fs.readFileSync('/tmp/alas-qa-private.json'))
const previous = JSON.parse(
  q.fs.readFileSync('/tmp/alas-boarding-regression.json'),
)
const path = '/tmp/alas-cabin-fixtures.json'
const d = q.fs.existsSync(path)
  ? JSON.parse(q.fs.readFileSync(path))
  : { flights: previous.flights, purchases: {} }
;(async () => {
  const { browser, page } = await q.launch()
  try {
    await q.login(page, 'CLIENTE', c.email, c.passwordA || c.password)
    for (const [key, count] of [
      ['domestic', 2],
      ['international', 1],
    ]) {
      if (d.purchases[key]) continue
      await q.openBooking(page, d.flights[key], null, 'ECONOMICA', count)
      await q.passengers(
        page,
        count,
        'CAB-' + key + '-',
        count > 1,
        'qa.cabin.' + key + '@example.invalid',
      )
      await page
        .getByRole('button', { name: 'Continuar a revisión', exact: true })
        .click()
      await page.getByText('Revisa tu itinerario', { exact: true }).waitFor()
      await page.getByRole('button', { name: /Pagar .*billetera/ }).click()
      const saved = page.waitForResponse(
        (r) =>
          r.url().endsWith('/sales/purchases/') &&
          r.request().method() === 'POST',
      )
      await page
        .getByRole('dialog')
        .getByRole('button', { name: 'Confirmar compra', exact: true })
        .click()
      const response = await saved
      q.assert.equal(response.status(), 201)
      d.purchases[key] = await response.json()
      q.fs.writeFileSync(path, JSON.stringify(d))
      await page
        .getByRole('heading', {
          name: 'Confirmación de Operación',
          exact: true,
        })
        .waitFor()
      console.log(
        'Eligible synthetic purchase',
        key,
        d.purchases[key].localizador,
      )
    }
    if (!d.reservation) {
      await q.openBooking(page, d.flights.domestic, null, 'ECONOMICA', 1)
      await q.passengers(
        page,
        1,
        'CAB-HOLD-',
        false,
        'qa.cabin.hold@example.invalid',
      )
      await page
        .getByRole('button', { name: 'Continuar a revisión', exact: true })
        .click()
      await page.getByText('Revisa tu itinerario', { exact: true }).waitFor()
      const waiting = page.waitForResponse(
        (r) =>
          r.url().endsWith('/sales/reservations/') &&
          r.request().method() === 'POST',
      )
      await page
        .getByRole('button', { name: /Apartar reserva temporal/ })
        .click()
      const response = await waiting
      q.assert.equal(response.status(), 201)
      d.reservation = await response.json()
      q.fs.writeFileSync(path, JSON.stringify(d))
      console.log('Unnumbered reservation hold created through UI')
    }
  } finally {
    await browser.close()
  }
})().catch((e) => {
  console.error(e.message)
  process.exitCode = 1
})
