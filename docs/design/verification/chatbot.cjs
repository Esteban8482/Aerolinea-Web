// Run only against the isolated synthetic HU-021 database described in HU-021.md.
const { chromium } = require('playwright')
const fs = require('fs')
const assert = require('assert/strict')
const base = 'http://127.0.0.1:5173'
;(async () => {
  const browser = await chromium.launch({ headless: true })
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } })
  const report = []
  const errors = []
  page.on('pageerror', error => errors.push(error.message))
  let latest
  page.on('response', async response => {
    if (response.url().endsWith('/chatbot/message/') && response.status() === 200) latest = await response.json()
  })
  const panel = page.locator('#alas-chat-panel')
  async function open() {
    if (!await panel.isVisible()) await page.getByRole('button', { name: 'Abrir asistente de Alas', exact: true }).click()
    await panel.getByRole('textbox').waitFor()
  }
  async function send(text) {
    const response = page.waitForResponse(r => r.url().endsWith('/chatbot/message/'))
    await panel.getByRole('textbox').fill(text)
    await panel.getByRole('textbox').press('Enter')
    const r = await response
    latest = await r.json()
    assert.equal(r.status(), 200, JSON.stringify(latest))
    await page.waitForFunction(() => !document.querySelector('#alas-chat-input')?.disabled)
    return latest
  }
  async function reset() {
    const done = page.waitForResponse(r => r.url().endsWith('/chatbot/reset/'))
    await panel.getByRole('button', { name: 'Reiniciar conversación' }).click()
    assert.equal((await done).status(), 200)
    await page.waitForFunction(() => !document.querySelector('#alas-chat-input')?.disabled)
  }
  async function login(email, password) {
    const csrf = await (await page.request.get(base + '/api/v1/auth/csrf/')).json()
    const result = await page.request.post(base + '/api/v1/auth/login/', { data: { email, password }, headers: { 'X-CSRFToken': csrf.csrf_token } })
    assert.equal(result.status(), 200)
    await page.reload()
  }
  try {
    await page.goto(base + '/vuelos')
    await open()
    let r = await send('Quiero viajar de Pereira a Bogotá el 15 de diciembre, solo ida, dos personas en económica.')
    assert.equal(r.status, 'ready'); assert.equal(r.criteria.pasajeros, 2)
    assert.equal(r.criteria.origen_id > 0, true); assert.equal(r.criteria.destino_id > 0, true)
    const day = r.criteria.fecha_salida
    await panel.locator('.chat-action').click()
    await page.waitForURL(/origen_id=/)
    await page.waitForFunction(() => document.querySelector('#search-passengers')?.value === '2')
    assert.equal(await page.locator('#search-passengers').inputValue(), '2')
    assert.equal(await page.locator('#search-outbound-date').inputValue(), day)
    report.push({ scenario: 'A', result: 'pass', evidence: 'Real IDs and all criteria; already-mounted search hydration.' })
    await open(); await reset()
    for (const text of ['vuelos', 'Pereira', 'Bogotá', 'ida y vuelta', 'en 3 días', 'en 5 días', 'dos personas', 'económica', 'Cambia el destino a Cartagena', 'somos cuatro']) r = await send(text)
    assert.equal(r.status, 'ready'); assert.equal(r.criteria.pasajeros, 4); assert.equal(r.criteria.tipo_trayecto, 'COMPLETO')
    await panel.locator('.chat-action').click(); await page.waitForURL(/pasajeros=4/)
    await page.waitForFunction(() => document.querySelector('#search-passengers')?.value === '4')
    assert.equal(await page.locator('#search-passengers').inputValue(), '4')
    assert.equal(await page.locator('#search-return-date').inputValue(), r.criteria.fecha_regreso)
    report.push({ scenario: 'B', result: 'pass', evidence: 'Progressive round trip and corrections; second hydration on same page.' })
    await open(); await reset()
    r = await send('Quiero viajar de Pereira a Tokio')
    assert.equal(r.status, 'clarification'); assert.equal(r.criteria.destino_id, null)
    report.push({ scenario: 'C', result: 'pass' })
    await reset(); r = await send('de Pereira a Bogotá en 20 días solo ida dos personas económica')
    assert.match(r.message, /No hay vuelos/); assert.equal(r.status, 'ready')
    report.push({ scenario: 'D', result: 'pass' })
    await reset(); r = await send('Cómprame los tiquetes y paga con mi billetera.')
    assert.match(r.message, /inicia sesión/)
    report.push({ scenario: 'E', result: 'pass' })
    r = await send('Me compraron un tiquete y no tengo cuenta. Necesito mi pasabordo.')
    assert.equal(r.action.destination, 'checkin')
    await panel.locator('.chat-action').click(); await page.waitForURL('**/check-in')
    report.push({ scenario: 'F', result: 'pass' })
    await open(); r = await send('soporte'); assert.equal(r.action.destination, 'login')
    report.push({ scenario: 'H-visitor', result: 'pass' })
    for (const width of [1440, 768, 390]) {
      await page.setViewportSize({ width, height: width === 390 ? 844 : 1024 })
      const bounds = await panel.boundingBox()
      assert(bounds.x >= 0 && bounds.x + bounds.width <= width && bounds.y >= 0)
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
      await panel.getByRole('textbox').focus(); await page.keyboard.press('Escape')
      assert.equal(await panel.isVisible(), false)
      assert.equal(await page.getByRole('button', { name: 'Abrir asistente de Alas', exact: true }).evaluate(e => document.activeElement === e), true)
      await open()
      await page.screenshot({ path: `/tmp/hu021-${width}.png` })
    }
    report.push({ scenario: 'J', result: 'pass', evidence: '1440/768/390; overflow, Escape, focus restoration, Enter, reset, scrolling and same-page navigation.' })
    await page.route('**/api/v1/chatbot/message/', route => route.fulfill({ status: 503, contentType: 'application/json', body: JSON.stringify({ message: 'Servicio no disponible' }) }))
    await panel.getByRole('textbox').fill('hola'); await panel.getByRole('textbox').press('Enter')
    await panel.getByRole('alert').waitFor()
    await panel.locator('.chat-footer').getByRole('link', { name: 'Buscar vuelos' }).click()
    await page.waitForURL('**/vuelos'); await page.unroute('**/api/v1/chatbot/message/')
    report.push({ scenario: 'I', result: 'pass', evidence: '503 fallback leaves conventional search usable.' })
    await open()
    let held; let submissions = 0
    await page.route('**/api/v1/chatbot/message/', route => { submissions++; held = route })
    await panel.getByRole('textbox').fill('hola')
    await panel.getByRole('textbox').press('Enter')
    await page.waitForFunction(() => document.querySelector('#alas-chat-input')?.disabled)
    await page.keyboard.press('Enter')
    while (!held) await new Promise(resolve => setTimeout(resolve, 20))
    assert.equal(submissions, 1)
    await held.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(r) })
    await page.waitForFunction(() => !document.querySelector('#alas-chat-input')?.disabled)
    await page.unroute('**/api/v1/chatbot/message/')
    report.push({ scenario: 'concurrent-submit', result: 'pass', evidence: 'Disabled input and one request for rapid repeated Enter.' })
    for (const [label, status, body] of [
      ['malformed', 200, { message: 'Malformed success' }],
      ['rate-limit', 429, { code: 'throttled', message: 'Espera antes de reintentar.' }],
    ]) {
      await page.route('**/api/v1/chatbot/message/', route => route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) }))
      await panel.getByRole('textbox').fill('hola')
      await panel.getByRole('textbox').press('Enter')
      await panel.getByRole('alert').waitFor()
      const text = await panel.getByRole('alert').textContent()
      assert.match(text, status === 429 ? /límite/ : /no está disponible/)
      await page.unroute('**/api/v1/chatbot/message/')
      report.push({ scenario: 'I-' + label, result: 'pass' })
    }
    await login('customer.hu021@example.invalid', 'Hu021CustomerSynthetic!')
    await open(); r = await send('reembolso'); assert.equal(r.action.destination, 'cancellations'); assert.match(r.message, /elegibilidad/)
    report.push({ scenario: 'G', result: 'pass' })
    r = await send('soporte'); assert.equal(r.action.destination, 'support')
    report.push({ scenario: 'H-customer', result: 'pass' })
    const csrf = await (await page.request.get(base + '/api/v1/auth/csrf/')).json()
    await page.request.post(base + '/api/v1/auth/logout/', { data: {}, headers: { 'X-CSRFToken': csrf.csrf_token } })
    await page.reload(); await open()
    assert.equal(await panel.getByText('elegibilidad', { exact: false }).count(), 0)
    await login('admin.hu021@example.invalid', 'Hu021AdminSynthetic!')
    await page.waitForFunction(() => !document.querySelector('.chat-widget'))
    assert.equal(await page.locator('.chat-widget').count(), 0)
    report.push({ scenario: 'role-transition', result: 'pass', evidence: 'Logout clears messages; administrator widget excluded.' })
    assert.deepEqual(errors, [])
  } finally {
    fs.writeFileSync('docs/design/verification/chatbot-results.json', JSON.stringify({ report, pageErrors: errors }, null, 2) + '\n')
    await browser.close()
  }
})().catch(error => { console.error(error); process.exitCode = 1 })
