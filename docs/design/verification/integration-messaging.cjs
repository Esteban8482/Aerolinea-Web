// Local verification only: creates synthetic conversations and a reply.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
;(async () => {
  const browser = await chromium.launch({
    headless: true,
    args: ['--no-sandbox'],
  })
  const page = await browser.newPage()
  const base = 'http://127.0.0.1:5173'
  await page.goto(base + '/login')
  await page.locator('#login-id').fill('cliente@alas.com')
  await page.locator('#login-pass').fill('Cliente12345!')
  await page
    .getByRole('button', { name: 'Iniciar sesión', exact: true })
    .click()
  await page.waitForURL((u) => u.pathname != '/login')
  async function post(data) {
    const csrf = await (
      await page.request.get(base + '/api/v1/auth/csrf/')
    ).json()
    return (
      await page.request.post(base + '/api/v1/communications/conversations/', {
        data,
        headers: { 'X-CSRFToken': csrf.csrf_token },
      })
    ).json()
  }
  const a = await post({
    asunto: 'Race Alpha ' + Date.now(),
    contenido: 'Primera consulta sintética',
  })
  const b = await post({
    asunto: 'Race Beta ' + Date.now(),
    contenido: 'Segunda consulta sintética',
  })
  await page.route(
    '**/api/v1/communications/conversations/*/',
    async (route) => {
      const response = await route.fetch()
      await new Promise((resolve) =>
        setTimeout(
          resolve,
          route
            .request()
            .url()
            .includes('/' + a.id + '/')
            ? 500
            : 30,
        ),
      )
      await route.fulfill({ response })
    },
  )
  await page.goto(base + '/mensajes')
  await page.getByRole('button').filter({ hasText: a.asunto }).click()
  await page.getByRole('button').filter({ hasText: b.asunto }).click()
  await page.getByRole('heading', { name: b.asunto, exact: true }).waitFor()
  await page.waitForTimeout(600)
  assert.equal(
    await page.getByRole('heading', { name: a.asunto, exact: true }).count(),
    0,
  )
  await page.getByRole('button').filter({ hasText: b.asunto }).click()
  assert.equal(
    await page.getByRole('heading', { name: b.asunto, exact: true }).count(),
    1,
  )
  await page
    .getByRole('textbox', { name: 'Escribe un mensaje en la conversación' })
    .fill('Respuesta al hilo seleccionado')
  const sent = page.waitForRequest((r) =>
    r.url().endsWith('/' + b.id + '/messages/'),
  )
  await page.getByRole('button', { name: 'Enviar', exact: true }).click()
  assert.equal(
    (await sent).postDataJSON().contenido,
    'Respuesta al hilo seleccionado',
  )
  console.log(
    'PASS reordered conversation details, reselection of current conversation, and reply target',
  )
  await browser.close()
})().catch((e) => {
  console.error(e)
  process.exit(1)
})
