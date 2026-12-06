// Review regression: administrator search must ignore responses for older filters.
const { chromium } = require('playwright')
const assert = require('assert/strict')
const fs = require('fs')
;(async () => {
  const browser = await chromium.launch({ headless: true })
  const page = await browser.newPage()
  const result = { latestSearchWins: false, pageErrors: [] }
  page.on('pageerror', error => result.pageErrors.push(error.message))
  try {
    const base = 'http://127.0.0.1:5173'
    await page.goto(base)
    const csrf = await (await page.request.get(base + '/api/v1/auth/csrf/')).json()
    const login = await page.request.post(base + '/api/v1/auth/login/', { data: { root_id: 'integrity-root', password: 'SyntheticIntegrityPassword2026!' }, headers: { 'X-CSRFToken': csrf.csrf_token } })
    assert.equal(login.status(), 200)
    await page.goto(base + '/administradores')
    await page.getByRole('heading', { name: 'Administradores', exact: true }).waitFor()
    let held
    const row = (name, id) => ({ count: 1, next: null, previous: null, results: [{ id, email: `review-${id}@example.invalid`, first_name: name, last_name: 'Prueba', document_number: 'REVIEW', phone: '', role: 'ADMINISTRADOR', is_active: true }] })
    await page.route('**/api/v1/users/administrators/?*', route => {
      const query = new URL(route.request().url()).searchParams.get('q')
      if (query === 'anterior') held = route
      else if (query === 'reciente') return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(row('Resultado reciente', 9002)) })
      else return route.continue()
    })
    await page.getByLabel('Buscar administrador').fill('anterior')
    for (let i = 0; !held && i < 100; i++) await page.waitForTimeout(20)
    assert(held)
    await page.getByLabel('Buscar administrador').fill('reciente')
    await page.getByText('Resultado reciente', { exact: true }).waitFor()
    await held.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(row('Resultado anterior', 9001)) })
    await page.waitForTimeout(150)
    assert.equal(await page.getByText('Resultado reciente', { exact: true }).count(), 1)
    assert.equal(await page.getByText('Resultado anterior', { exact: true }).count(), 0)
    result.latestSearchWins = true
    assert.deepEqual(result.pageErrors, [])
  } finally {
    fs.writeFileSync('docs/design/verification/final-review-results.json', JSON.stringify(result, null, 2) + '\n')
    await browser.close()
  }
})().catch(error => { console.error(error); process.exitCode = 1 })
