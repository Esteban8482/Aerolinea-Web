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
  let quotes = 0,
    purchases = []
  let first = true
  let account = 101
  await page.route('**/api/v1/auth/profile/', (r) =>
    r.fulfill({ json: { id: account } }),
  )
  await page.route('**/api/v1/sales/wallet/', (r) =>
    r.fulfill({ json: { balance: '1000000.00' } }),
  )
  await page.route('**/api/v1/sales/quote/', (r) => {
    quotes++
    return r.fulfill({ json: { total: '150000.00' } })
  })
  await page.route('**/api/v1/sales/purchases/', (r) => {
    purchases.push({
      key: r.request().headers()['idempotency-key'],
      body: r.request().postDataJSON(),
    })
    if (first) {
      first = false
      return r.abort('failed')
    }
    return r.fulfill({ json: { id: 1, localizador: 'SYN001' } })
  })
  async function harness() {
    await page.goto(base)
    await page.evaluate(async () => {
      const React = await import('/node_modules/.vite/deps/react.js')
      const DOM = await import('/node_modules/.vite/deps/react-dom_client.js')
      const ops = await import('/src/operations.ts')
      const root = DOM.default.createRoot(
        document.body.appendChild(document.createElement('div')),
      )
      function Harness() {
        window.purchaseTest = ops.useConfirmedPurchase()
        window.keyTest = ops.useOperationKey('deposit')
        return null
      }
      root.render(React.default.createElement(Harness))
    })
    await page.waitForFunction(() => window.purchaseTest && window.keyTest)
  }
  await harness()
  const payload = {
    vuelo_id: 1,
    clase: 'ECONOMICA',
    tipo_trayecto: 'UNICO',
    viajeros: [{ documento: 'SYNTHETIC-PRIVATE' }],
  }
  const failed = await page.evaluate(async (p) => {
    try {
      await window.purchaseTest(p, { vuelo_id: 1 }, async () => true)
      return false
    } catch {
      return true
    }
  }, payload)
  assert(failed)
  assert.equal(quotes, 1)
  const metadata = await page.evaluate(() => JSON.stringify(sessionStorage))
  assert(!metadata.includes('SYNTHETIC-PRIVATE'))
  await harness()
  await page.evaluate(
    async (p) => window.purchaseTest(p, { vuelo_id: 1 }, async () => true),
    payload,
  )
  assert.equal(quotes, 1)
  assert.equal(purchases[0].key, purchases[1].key)
  assert.deepEqual(purchases[0].body, purchases[1].body)
  console.log(
    'PASS uncertain purchase survives refresh with identical key and amount, without requoting or storing passenger data',
  )
  const key = await page.evaluate(() =>
    window.keyTest.forRequest({ monto: '1000', medio_pago_id: 1 }),
  )
  await harness()
  const again = await page.evaluate(() =>
    window.keyTest.forRequest({ monto: '1000', medio_pago_id: 1 }),
  )
  assert.equal(key, again)
  account = 202
  const other = await page.evaluate(() =>
    window.keyTest.forRequest({ monto: '1000', medio_pago_id: 1 }),
  )
  assert.notEqual(key, other)
  console.log('PASS operation key survives refresh and is isolated by account')
  await page.evaluate(() => window.keyTest.clear())
  await page.route('**/api/v1/sales/purchases/', async (r) => {
    purchases.push({
      key: r.request().headers()['idempotency-key'],
      body: r.request().postDataJSON(),
    })
    await new Promise((done) => setTimeout(done, 100))
    await r.fulfill({ json: { id: 2 } })
  })
  const count = purchases.length
  await page.evaluate(
    async (p) =>
      Promise.all([
        window.purchaseTest(p, { vuelo_id: 1 }, async () => true),
        window.purchaseTest(p, { vuelo_id: 1 }, async () => true),
      ]),
    payload,
  )
  assert.equal(purchases.length, count + 1)
  console.log('PASS duplicate concurrent purchase suppressed')
  await browser.close()
})().catch((e) => {
  console.error(e)
  process.exit(1)
})
