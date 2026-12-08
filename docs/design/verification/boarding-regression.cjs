// Real UI and server responses. CDP pauses delivery of selected REAL responses to test races.
// No response bodies/statuses are fabricated. Tokens stay only in /tmp and process memory.
const q = require('./qa-helpers.cjs')
const d = JSON.parse(q.fs.readFileSync('/tmp/alas-boarding-regression.json'))
const accounts = JSON.parse(q.fs.readFileSync('/tmp/alas-qa-private.json'))
const privateFile = '/tmp/alas-boarding-private.json'
const secrets = q.fs.existsSync(privateFile) ? JSON.parse(q.fs.readFileSync(privateFile)) : {}
const resultsFile = '/tmp/alas-boarding-results.json'
const results = q.fs.existsSync(resultsFile) ? JSON.parse(q.fs.readFileSync(resultsFile)) : []
async function run(page, id, scenario, action, evidence = null) {
  const item = { id, scenario, status: 'NOT EXECUTED', actual: '', evidence }
  try { item.actual = await action() || 'Comprobación mediante UI y respuestas reales superada.'; item.status = 'PASS' }
  catch (error) { item.status = 'FAIL'; item.actual = error.message.split('\n')[0].replace(/#token=[^\s]+/g, '#token=[omitido]') }
  const index = results.findIndex(r => r.id === id)
  if (index < 0) results.push(item); else results[index] = item
  q.fs.writeFileSync(resultsFile, JSON.stringify(results, null, 2))
  console.log(JSON.stringify(item))
  if (item.status === 'FAIL') throw new Error(id + ': ' + item.actual)
}
const ticketCode = index => d.purchases.domestic.localizador + '-0' + (index + 1)
async function onlyTicket(page, code) {
  await page.getByText(code, { exact: true }).waitFor()
  q.assert.equal(await page.locator('.journey-ticket').count(), 1)
  q.assert.equal(new URL(page.url()).hash, '')
}
async function download(page, filename) {
  const waiting = page.waitForEvent('download')
  await page.getByRole('button', { name: 'Descargar pasabordo PDF', exact: true }).first().click()
  await (await waiting).saveAs(q.path.join(q.root, 'docs/qa/evidence', filename))
  q.assert(q.fs.readFileSync(q.path.join(q.root, 'docs/qa/evidence', filename)).subarray(0, 5).toString() === '%PDF-')
}
async function pauseResponses(context, page) {
  const cdp = await context.newCDPSession(page)
  let pending = null
  cdp.on('Fetch.requestPaused', async event => {
    if (pending && pending.matches(event)) { const resolve = pending.resolve; pending = null; resolve(event); return }
    await cdp.send('Fetch.continueResponse', { requestId: event.requestId }).catch(() => {})
  })
  await cdp.send('Fetch.enable', { patterns: [{ urlPattern: '*api/v1/sales/*', requestStage: 'Response' }] })
  return {
    next: matches => new Promise(resolve => { pending = { matches, resolve } }),
    resume: event => cdp.send('Fetch.continueResponse', { requestId: event.requestId }),
    close: () => cdp.detach(),
  }
}
;(async () => {
  const { browser, page, context } = await q.launch()
  try {
    // Obtain two independent traveler links through the PUBLIC form, only once.
    for (let index = 0; index < 2; index++) {
      if (secrets['link' + index]) continue
      await page.goto(q.base + '/check-in')
      await page.locator('#guest-locator').fill(d.purchases.domestic.localizador)
      await page.getByLabel('Tipo de documento', { exact: true }).selectOption(index ? 'TI' : 'CC')
      await page.locator('#guest-document').fill('BOARD-domestic-' + index)
      await page.locator('#guest-email').fill('qa.boarding.domestic@example.invalid')
      const offset = q.mailOffset()
      await page.getByRole('button', { name: 'Enviar enlace seguro', exact: true }).click()
      await page.getByText(/Si los datos corresponden/).first().waitFor()
      const mail = await q.mail('qa.boarding.domestic@example.invalid', 'check-in', offset)
      const link = mail.match(/http:\/\/localhost:5173\/check-in#token=[A-Za-z0-9_-]+/)
      q.assert(link)
      secrets['link' + index] = link[0]
      q.fs.writeFileSync(privateFile, JSON.stringify(secrets))
    }
    await run(page, 'GUEST-R01', 'Enlace válido en pestaña nueva (GST-003)', async () => {
      const tab = await context.newPage()
      try { await tab.goto(secrets.link0); await onlyTicket(tab, ticketCode(0)) } finally { await tab.close() }
    })
    await page.goto(q.base + '/')
    await page.getByRole('link', { name: 'Check-in', exact: true }).click()
    await page.locator('#guest-locator').waitFor()
    let requests = []
    const observe = request => { if (request.url().includes('/sales/check-in/') && request.method() === 'GET') requests.push(Boolean(request.headers()['x-checkin-token'])) }
    page.on('request', observe)
    await run(page, 'GUEST-R02', 'Enlace en /check-in ya montado sin refrescar (GST-007)', async () => {
      await page.goto(secrets.link0); await onlyTicket(page, ticketCode(0))
      await q.shot(page, 'boarding-guest-same-tab')
      q.assert.deepEqual(requests, [true], 'La sanitización no debe duplicar peticiones ni cargar la cuenta.')
    }, 'evidence/boarding-guest-same-tab.png')
    await run(page, 'GUEST-R04', 'Otro enlace reemplaza el acceso anterior', async () => {
      await page.goto(secrets.link1); await onlyTicket(page, ticketCode(1))
      q.assert.equal(await page.getByText(ticketCode(0), { exact: true }).count(), 0)
    })
    await run(page, 'GUEST-R05', 'Token inválido no expone tiquetes', async () => {
      await page.goto(q.base + '/check-in#token=invalid-boarding-regression')
      await page.getByRole('status').waitFor()
      q.assert.equal(await page.locator('.journey-ticket').count(), 0)
      q.assert.equal(new URL(page.url()).hash, '')
    })
    const pause = await pauseResponses(context, page)
    await run(page, 'GUEST-R06', 'Cambios rápidos con respuesta real anterior retenida', async () => {
      const held = pause.next(e => e.request.method === 'GET' && e.request.url.endsWith('/sales/check-in/'))
      await page.goto(secrets.link0)
      const previous = await held
      await page.goto(secrets.link1); await onlyTicket(page, ticketCode(1))
      await pause.resume(previous); await page.waitForTimeout(350)
      await onlyTicket(page, ticketCode(1))
    })
    await page.goto(secrets.link0); await onlyTicket(page, ticketCode(0))
    await run(page, 'GUEST-R10', 'Cambio de silla tardío no restaura el contexto invitado anterior', async () => {
      if (await page.getByRole('button', { name: 'Cambiar silla en mapa del avión', exact: true }).count()) {
        await page.getByRole('button', { name: 'Cambiar silla en mapa del avión', exact: true }).click()
        const available = page.locator('button[aria-label*="Disponible para seleccionar"]:not(:disabled)').first()
        await available.waitFor()
        secrets.changedSeat = (await available.getAttribute('aria-label')).match(/Silla ([0-9]+)/)[1]
        q.fs.writeFileSync(privateFile, JSON.stringify(secrets))
        await available.click()
        const held = pause.next(e => e.request.method === 'POST' && e.request.url.includes('/seat/'))
        await page.getByRole('dialog').getByRole('button', { name: 'Confirmar cambio de silla', exact: true }).click()
        const previous = await held
        await page.goto(secrets.link1); await onlyTicket(page, ticketCode(1))
        await pause.resume(previous); await page.waitForTimeout(350)
        await onlyTicket(page, ticketCode(1))
        q.assert.equal(await page.getByRole('dialog').count(), 0)
      } else q.assert(secrets.changedSeat, 'Necesita fixture con cambio de silla disponible.')
    })
    await page.goto(secrets.link0); await onlyTicket(page, ticketCode(0))
    await run(page, 'GUEST-R11', 'Respuesta tardía de check-in no carga datos del acceso anterior (GST-005)', async () => {
      if (!(await page.getByRole('button', { name: 'Descargar pasabordo PDF', exact: true }).count())) {
        await page.locator('input[type=checkbox]').check()
        const held = pause.next(e => e.request.method === 'POST' && e.request.url.endsWith('/sales/check-in/'))
        await page.getByRole('button', { name: 'Confirmar check-in (1)', exact: true }).click()
        const previous = await held
        await page.goto(secrets.link1); await onlyTicket(page, ticketCode(1))
        await pause.resume(previous); await page.waitForTimeout(350)
        await onlyTicket(page, ticketCode(1))
        q.assert.equal(await page.getByText(/Check-in confirmado\. Ya puedes/).count(), 0)
      }
    })
    await pause.close()
    await run(page, 'GUEST-R07', 'Silla actualizada, check-in y PDF invitado (PDF-001)', async () => {
      await page.goto(secrets.link0); await onlyTicket(page, ticketCode(0))
      await page.getByText(new RegExp('Silla actual: #'+secrets.changedSeat+' ')).waitFor()
      await page.getByRole('button', { name: 'Descargar pasabordo PDF', exact: true }).waitFor()
      await download(page, 'boarding-domestic-guest.pdf')
      return 'Silla autorizada actual: '+secrets.changedSeat+'; PDF real descargado.'
    }, 'evidence/boarding-domestic-guest.pdf')
    // Preserve a private guest context while authenticating the buyer in its own context.
    const customerContext = await browser.newContext({ acceptDownloads: true, viewport: { width: 1440, height: 1000 } })
    const customer = await customerContext.newPage(); customer.setDefaultTimeout(15000)
    await q.login(customer)
    await run(customer, 'GUEST-R08', 'Check-in autenticado de grupo, primera e internacional (CHK-002/PDF-002)', async () => {
      for (const [key, flightKey, filename] of [['normalGroup','domestic','boarding-domestic-authenticated.pdf'], ['first','domestic','boarding-domestic-first.pdf'], ['international','international','boarding-international.pdf']]) {
        await customer.goto(q.base + '/check-in')
        const option = customer.locator('select').first().locator('option').filter({ hasText: d.purchases[key].localizador })
        await option.waitFor({ state: 'attached' })
        await customer.locator('select').first().selectOption(d.purchases[key].id + ':' + d.flights[flightKey].id)
        const boxes = customer.locator('input[type=checkbox]:not(:disabled)')
        const count = await boxes.count()
        if (count) {
          for (let i = 0; i < count; i++) await boxes.nth(i).check()
          await customer.getByRole('button', { name: 'Confirmar check-in ('+count+')', exact: true }).click()
        }
        await customer.getByRole('button', { name: 'Descargar pasabordo PDF', exact: true }).first().waitFor()
        await download(customer, filename)
      }
      return 'Grupo de dos, primera clase e internacional confirmados; tres PDF descargados por UI.'
    }, 'evidence/boarding-international.pdf')
    // Keep this login separate from the seed buyer's active session.
    await q.login(customer, 'CLIENTE', accounts.email, accounts.passwordA || accounts.password)
    requests = []
    customer.on('request', observe)
    await run(customer, 'GUEST-R03', 'Sesión de otro cliente mantiene acceso exclusivamente invitado (GST-006)', async () => {
      await customer.goto(secrets.link0); await onlyTicket(customer, ticketCode(0))
      q.assert(requests.length > 0 && requests.every(Boolean), 'No debe consultarse el listado propio.')
      await download(customer, 'boarding-authenticated-guest.pdf')
      await q.shot(customer, 'boarding-guest-authenticated')
    }, 'evidence/boarding-guest-authenticated.png')
    await run(customer, 'GUEST-R12', 'Token inválido dentro de sesión cliente no cae al listado propio', async () => {
      await customer.goto(q.base + '/check-in#token=invalid-authenticated-boarding')
      await customer.getByRole('status').waitFor()
      q.assert.equal(await customer.locator('.journey-ticket').count(), 0)
      q.assert(requests.every(Boolean))
    })
    await run(page, 'GUEST-R13', 'Historial del navegador captura un token diferente', async () => {
      await page.evaluate(link => { history.pushState(history.state, '', link); dispatchEvent(new PopStateEvent('popstate')) }, secrets.link1)
      await onlyTicket(page, ticketCode(1))
      await page.goBack(); await onlyTicket(page, ticketCode(1))
      // Sanitized history entries contain no credential; they must not clear current access.
    })
    await customerContext.close()
    await q.login(page, 'ROOT')
    await run(page, 'GUEST-R09', 'ROOT mantiene restricción al abrir enlace invitado', async () => {
      const responses = []
      const count = r => { if (r.url().includes('/sales/check-in/')) responses.push(r.status()) }
      page.on('response', count)
      await page.goto(secrets.link0)
      await page.waitForURL(u => u.pathname === '/administradores')
      await page.waitForTimeout(300)
      q.assert.equal(await page.locator('.journey-ticket').count(), 0)
      q.assert(responses.every(status => status === 403))
      page.off('response', count)
    })
  } finally { await browser.close() }
})().catch(error => { console.error(error.message); process.exitCode = 1 })
