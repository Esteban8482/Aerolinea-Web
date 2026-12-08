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
 const {browser,page,context}=await q.launch()
 try {
  await page.goto(q.base+'/check-in');await page.locator('#guest-locator').waitFor()
  let observed=[];page.on('request',r=>{if(r.url().endsWith('/sales/check-in/')&&r.method()==='GET')observed.push(Boolean(r.headers()['x-checkin-token']))})
  await run(page,'GUEST-R02','Enlace en /check-in ya montado sin refrescar (GST-007)',async()=>{await page.goto(secrets.link0);await onlyTicket(page,ticketCode(0));q.assert.deepEqual(observed,[true]);await q.shot(page,'boarding-guest-same-tab')},'evidence/boarding-guest-same-tab.png')
  await run(page,'GUEST-R16','Fragmento directo y navegación atrás/adelante mantienen el acceso capturado',async()=>{await page.evaluate(link=>{window.location.hash=new URL(link).hash},secrets.link1);await onlyTicket(page,ticketCode(1));await page.goBack();await onlyTicket(page,ticketCode(1));await page.goForward();await onlyTicket(page,ticketCode(1))})
  const pause=await pauseResponses(context,page)
  await run(page,'GUEST-R06','Cambios rápidos con respuesta real anterior retenida',async()=>{const held=pause.next(e=>e.request.method==='GET'&&e.request.url.endsWith('/sales/check-in/'));await page.goto(secrets.link0);const old=await held;await page.goto(secrets.link1);await onlyTicket(page,ticketCode(1));await pause.resume(old);await page.waitForTimeout(300);await onlyTicket(page,ticketCode(1))})
  await pause.close()
  await page.goto(secrets.link0);await onlyTicket(page,ticketCode(0));await download(page,'boarding-domestic-guest.pdf')
  await page.goto(secrets.link1);await onlyTicket(page,ticketCode(1));await download(page,'boarding-domestic-minor.pdf')
  await q.login(page)
  for(const [key,flightKey,filename] of [['normalGroup','domestic','boarding-domestic-authenticated.pdf'],['first','domestic','boarding-domestic-first.pdf'],['international','international','boarding-international.pdf']]){await page.goto(q.base+'/check-in');await page.locator('select').first().locator('option').filter({hasText:d.purchases[key].localizador}).waitFor({state:'attached'});await page.locator('select').first().selectOption(d.purchases[key].id+':'+d.flights[flightKey].id);await download(page,filename)}
  await q.login(page,'CLIENTE',accounts.email,accounts.passwordA||accounts.password)
  await run(page,'GUEST-R03','Sesión de otro cliente mantiene acceso exclusivamente invitado (GST-006)',async()=>{observed=[];await page.goto(secrets.link0);await onlyTicket(page,ticketCode(0));q.assert(observed.length>0&&observed.every(Boolean));await download(page,'boarding-authenticated-guest.pdf');await q.shot(page,'boarding-guest-authenticated')},'evidence/boarding-guest-authenticated.png')
 }finally{await browser.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1})
