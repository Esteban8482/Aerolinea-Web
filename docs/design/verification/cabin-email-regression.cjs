const q = require('./qa-helpers.cjs')
const a = JSON.parse(q.fs.readFileSync('/tmp/alas-qa-private.json'))
const file = '/tmp/alas-cabin-fixtures.json',
  d = JSON.parse(q.fs.readFileSync(file))
;(async () => {
  const { browser, page } = await q.launch()
  try {
    await q.login(page, 'CLIENTE', a.email, a.passwordA || a.password)
    if (!d.purchases.first) {
      await q.openBooking(page, d.flights.domestic, null, 'PRIMERA_CLASE', 1)
      await q.passengers(
        page,
        1,
        'CAB-FIRST-',
        false,
        'qa.cabin.first@example.invalid',
      )
      await page
        .getByRole('button', { name: 'Continuar a revisión', exact: true })
        .click()
      await page.getByText('Revisa tu itinerario', { exact: true }).waitFor()
      await page.getByRole('button', { name: /Pagar .*billetera/ }).click()
      const pending = page.waitForResponse(
        (r) =>
          r.url().endsWith('/sales/purchases/') &&
          r.request().method() === 'POST',
      )
      await page
        .getByRole('dialog')
        .getByRole('button', { name: 'Confirmar compra', exact: true })
        .click()
      const response = await pending
      q.assert.equal(response.status(), 201)
      d.purchases.first = await response.json()
      q.fs.writeFileSync(file, JSON.stringify(d))
      await page
        .getByRole('heading', {
          name: 'Confirmación de Operación',
          exact: true,
        })
        .waitFor()
    }
    await page.goto(q.base + '/check-in')
    await page
      .locator('select')
      .first()
      .locator('option')
      .filter({ hasText: d.purchases.first.localizador })
      .waitFor({ state: 'attached' })
    await page
      .locator('select')
      .first()
      .selectOption(d.purchases.first.id + ':' + d.flights.domestic.id)
    const article = page
      .locator('.journey-ticket')
      .filter({ hasText: d.purchases.first.localizador })
    const code = d.purchases.first.tiquetes[0].silla.codigo_silla
    await article.getByText('Silla actual: ' + code, { exact: false }).waitFor()
    if (await article.locator('input[type=checkbox]:not(:disabled)').count()) {
      await article.locator('input[type=checkbox]').check()
      await page
        .getByRole('button', { name: 'Confirmar check-in (1)', exact: true })
        .click()
    }
    await article
      .getByRole('button', { name: 'Descargar pasabordo PDF', exact: true })
      .waitFor()
    const waiting = page.waitForEvent('download')
    await article
      .getByRole('button', { name: 'Descargar pasabordo PDF', exact: true })
      .click()
    await (
      await waiting
    ).saveAs(q.path.join(q.root, 'docs/qa/evidence/cabin-first-boarding.pdf'))
    console.log('First-class actual PDF downloaded; authoritative seat', code)
  } finally {
    await browser.close()
  }
})().catch((e) => {
  console.error(e.message)
  process.exitCode = 1
})
