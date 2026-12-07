// Local verification only: use an isolated synthetic database and the existing Playwright installation.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
;(async () => {
  const browser = await chromium.launch({
    headless: true,
    args: ['--no-sandbox'],
  })
  const base = 'http://127.0.0.1:5173'
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  async function post(path, data) {
    const csrf = await (
      await context.request.get(base + '/api/v1/auth/csrf/')
    ).json()
    const response = await context.request.post(base + '/api/v1' + path, {
      data,
      headers: { 'X-CSRFToken': csrf.csrf_token },
    })
    return response
  }
  async function login(identifier, password) {
    await page.goto(base + '/login')
    await page.locator('#login-id').fill(identifier)
    await page.locator('#login-pass').fill(password)
    await page
      .getByRole('button', { name: 'Iniciar sesión', exact: true })
      .click()
    await page.waitForURL((u) => u.pathname != '/login')
  }
  await page.goto(base + '/registro')
  const link = page.locator('a[href*="registration-policy/document"]')
  await link.waitFor()
  assert.equal(
    (await context.request.get(await link.getAttribute('href'))).status(),
    200,
  )
  console.log('PASS registration form and policy document')
  await page.goto(base + '/check-in')
  await page.locator('form').waitFor()
  console.log('PASS guest check-in request form')
  await login('cliente@alas.com', 'Cliente12345!')
  console.log('PASS customer login')
  const all = await (
    await context.request.get(base + '/api/v1/flights/')
  ).json()
  const flights = Array.isArray(all) ? all : all.results
  const out = flights.find((f) => f.codigo_vuelo === 'XX0001')
  const ret = flights.find((f) => f.codigo_vuelo === 'XX0002')
  assert(out && ret)
  const params = new URLSearchParams({
    tipo_trayecto: 'COMPLETO',
    origen_id: String(out.origen_id),
    destino_id: String(out.destino_id),
    fecha_salida: out.fecha_salida,
    fecha_regreso: ret.fecha_salida,
    pasajeros: '1',
    clase: 'ECONOMICA',
  })
  await page.goto(base + '/vuelos?' + params)
  await page
    .getByRole('button', { name: 'Seleccionar ida', exact: true })
    .first()
    .click()
  await page
    .getByRole('button', { name: 'Seleccionar regreso', exact: true })
    .first()
    .click()
  await page
    .getByRole('heading', { name: 'Reserva y Compra de Tiquetes' })
    .waitFor()
  assert(
    (await page.locator('body').innerText()).includes(
      'Regreso: ' + ret.codigo_vuelo,
    ),
  )
  await page.getByRole('button', { name: 'Cerrar ventana' }).click()
  await page.getByRole('button', { name: 'Continuar', exact: true }).click()
  assert(
    (await page.locator('body').innerText()).includes(
      'Regreso: ' + ret.codigo_vuelo,
    ),
  )
  console.log('PASS round-trip close/reopen preserves return')
  await page.waitForFunction(
    () => document.querySelector('#traveller-0-nombres')?.value,
  )
  await page.locator('#traveller-0-documento').fill('BROWSER-' + Date.now())
  await page.locator('#traveller-0-nombre_contacto').fill('Contacto Sintético')
  await page.locator('#traveller-0-telefono_contacto').fill('3007654321')
  await page.getByRole('button', { name: 'Continuar a revisión' }).click()
  await page.waitForTimeout(1500)
  await page
    .getByRole('button', { name: 'Apartar reserva temporal', exact: false })
    .waitFor()
  const reserved = page.waitForResponse(
    (r) =>
      r.url().includes('/sales/reservations/') &&
      r.request().method() === 'POST',
  )
  await page
    .getByRole('button', { name: 'Apartar reserva temporal', exact: false })
    .click()
  const reserveResponse = await reserved
  assert.equal(reserveResponse.status(), 201)
  const body = reserveResponse.request().postDataJSON()
  assert.equal(body.tipo_trayecto, 'COMPLETO')
  assert.equal(body.vuelo_regreso_id, ret.id)
  console.log('PASS round-trip reservation payload and backend creation')
  await page.goto(base + '/check-in#token=invalid-synthetic-token')
  const checkRequests = []
  page.on('request', (r) => {
    if (r.url().includes('/sales/check-in/')) checkRequests.push(r)
  })
  await page.reload()
  await page.getByText('Check-in y pasabordo', { exact: true }).waitFor()
  await page.waitForTimeout(1200)
  assert(checkRequests.length)
  assert(
    checkRequests.every(
      (r) => r.headers()['x-checkin-token'] === 'invalid-synthetic-token',
    ),
  )
  console.log(
    'PASS authenticated customer guest link exclusively sends guest header',
  )
  const a = await post('/communications/conversations/', {
    asunto: 'Consulta Alfa',
    contenido: 'Primera consulta sintética',
  })
  assert.equal(a.status(), 201)
  const b = await post('/communications/conversations/', {
    asunto: 'Consulta Beta',
    contenido: 'Segunda consulta sintética',
  })
  assert.equal(b.status(), 201)
  await page.goto(base + '/mensajes')
  await page
    .getByRole('button')
    .filter({ hasText: 'Consulta Alfa' })
    .first()
    .click()
  await page
    .getByRole('button')
    .filter({ hasText: 'Consulta Beta' })
    .first()
    .click()
  await page
    .getByRole('heading', { name: 'Consulta Beta', exact: true })
    .waitFor()
  assert.equal(
    await page
      .getByRole('heading', { name: 'Consulta Alfa', exact: true })
      .count(),
    0,
  )
  console.log('PASS rapid conversation switching')
  await post('/auth/logout/', {})
  await login('admin@alas.com', 'Admin12345!')
  await page
    .getByRole('button', { name: 'Abrir asistente de Alas' })
    .waitFor({ state: 'hidden' })
  assert.equal(
    await page.getByRole('button', { name: 'Abrir asistente de Alas' }).count(),
    0,
  )
  for (const [path, method] of [
    ['/chatbot/options/', 'get'],
    ['/chatbot/message/', 'post'],
    ['/chatbot/reset/', 'post'],
  ]) {
    const r =
      method === 'get'
        ? await context.request.get(base + '/api/v1' + path)
        : await post(
            path,
            method === 'post' && path.includes('message')
              ? { message: 'Hola' }
              : {},
          )
    assert.equal(r.status(), 403)
  }
  console.log(
    'PASS administrator chatbot invisible and all endpoints forbidden',
  )
  await post('/auth/logout/', {})
  await login('root', 'Root12345678!')
  await page
    .getByRole('button', { name: 'Abrir asistente de Alas' })
    .waitFor({ state: 'hidden' })
  assert.equal(
    await page.getByRole('button', { name: 'Abrir asistente de Alas' }).count(),
    0,
  )
  assert.equal(
    (await context.request.get(base + '/api/v1/flights/')).status(),
    403,
  )
  assert.equal(
    (await context.request.get(base + '/api/v1/chatbot/options/')).status(),
    403,
  )
  console.log('PASS ROOT login and commercial/chatbot restrictions')
  assert.deepEqual(errors, [])
  console.log('PASS no browser runtime exceptions')
  await browser.close()
})().catch((e) => {
  console.error(e)
  process.exit(1)
})
