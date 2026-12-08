// Read-only verification of the embedded check-in map on previously purchased tickets.
const q = require('./qa-helpers.cjs')
const a = JSON.parse(q.fs.readFileSync('/tmp/alas-qa-private.json'))
const old = JSON.parse(q.fs.readFileSync('/tmp/alas-qa-records.json'))
;(async () => {
  const { browser, page } = await q.launch()
  try {
    await q.login(page, 'CLIENTE', a.email, a.passwordA || a.password)
    await page.goto(q.base + '/check-in')
    for (const [purchase, flight, count] of [
      [old.purchases.roundDirect, old.flights.out, 150],
      [old.purchases.internationalRound, old.flights.intl, 250],
    ]) {
      const select = page.locator('select').first()
      await select
        .locator('option')
        .filter({ hasText: purchase.localizador })
        .first()
        .waitFor({ state: 'attached' })
      await select.selectOption(purchase.id + ':' + flight.id)
      await page
        .getByRole('button', {
          name: 'Cambiar silla en mapa del avión',
          exact: true,
        })
        .first()
        .click()
      await page.locator('.aircraft-seat').first().waitFor()
      q.assert.equal(await page.locator('.aircraft-seat').count(), count)
      for (const width of [1440, 768, 390]) {
        await page.setViewportSize({ width, height: 1000 })
        q.assert(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth + 1,
          ),
        )
        const buttons = await page
          .locator('.aircraft-seat')
          .evaluateAll((nodes) => nodes.map((n) => n.getBoundingClientRect()))
        for (const rect of buttons)
          q.assert(rect.width >= 44 && rect.height >= 48)
        await page.locator('.aircraft-seat').last().scrollIntoViewIfNeeded()
      }
      console.log('Embedded check-in map:', count, 'seats; 1440/768/390 PASS')
    }
    const current = JSON.parse(
      q.fs.readFileSync('/tmp/alas-cabin-fixtures.json'),
    )
    await page.setViewportSize({ width: 1440, height: 1000 })
    await page.goto(q.base + '/mis-viajes')
    const card = page
      .locator('article')
      .filter({ hasText: current.purchases.international.localizador })
    await card
      .getByText('Silla ' + current.changes.international.code, { exact: true })
      .waitFor()
    await card.screenshot({
      path: q.path.join(q.root, 'docs/qa/evidence/cabin-updated-history.png'),
    })
  } finally {
    await browser.close()
  }
})().catch((e) => {
  console.error(e.message)
  process.exitCode = 1
})
