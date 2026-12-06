// Isolated synthetic integration server only. No production accounts or data.
const { chromium } = require('playwright')
const assert = require('assert/strict')
const fs = require('fs')
const base = 'http://127.0.0.1:5173'
;(async () => {
  const browser = await chromium.launch({ headless: true })
  const page = await browser.newPage()
  const results = []; const errors = []
  page.on('pageerror', error => errors.push(error.message))
  async function post(path, data) {
    const csrf = await (await page.request.get(base + '/api/v1/auth/csrf/')).json()
    return page.request.post(base + '/api/v1' + path, { data, headers: { 'X-CSRFToken': csrf.csrf_token } })
  }
  try {
    await page.goto(base)
    assert.equal((await post('/auth/login/', { root_id: 'integrity-root', password: 'SyntheticIntegrityPassword2026!' })).status(), 200)
    for (const width of [1440, 390]) {
      await page.setViewportSize({ width, height: width === 390 ? 844 : 1000 })
      for (const route of ['/', '/vuelos?origen_id=1', '/catalogo', '/noticias', '/check-in#token=synthetic', '/mis-viajes', '/historial', '/billetera', '/mensajes', '/recomendaciones', '/cancelaciones', '/registro']) {
        await page.goto(base + route)
        await page.waitForURL('**/administradores')
        await page.getByRole('heading', { name: /administradores/i }).first().waitFor()
        assert.equal(await page.locator('.chat-widget').count(), 0)
      }
      assert.equal(await page.locator('.site-header a[href="/vuelos"]').count(), 0)
      assert.equal(await page.locator('.site-header a[href="/check-in"]').count(), 0)
      assert(await page.getByRole('button', { name: 'Cerrar sesión' }).isVisible())
      await page.getByRole('button', { name: 'Ver / editar' }).first().click()
      const dialog = page.getByRole('dialog')
      await dialog.waitFor()
      await dialog.getByLabel('Teléfono').fill('+57 310' + String(width).padStart(7, '0'))
      await dialog.getByRole('button', { name: 'Guardar cambios' }).click()
      await dialog.waitFor({ state: 'hidden' })
      await page.getByRole('button', { name: 'Desactivar', exact: true }).first().click()
      await page.getByRole('dialog').getByRole('button', { name: 'Confirmar cambio de estado' }).click()
      await page.getByRole('dialog').waitFor({ state: 'hidden' })
      await page.getByRole('button', { name: 'Reactivar', exact: true }).first().click()
      await page.getByRole('dialog').getByRole('button', { name: 'Confirmar cambio de estado' }).click()
      await page.getByRole('dialog').waitFor({ state: 'hidden' })
      await page.goto(base + '/perfil')
      await page.getByRole('heading', { name: /Cambiar mi contraseña/i }).first().waitFor()
      assert.equal(await page.locator('.chat-widget').count(), 0)
      await page.screenshot({ path: `/tmp/final-integrity-root-${width}.png` })
      results.push({ width, status: 'pass', checks: ['direct-route isolation', 'navigation', 'edit', 'confirmed deactivation', 'reactivation', 'own security', 'logout control', 'no chatbot'] })
    }
    assert.deepEqual(errors, [])
  } finally {
    fs.writeFileSync('docs/design/verification/final-integrity-results.json', JSON.stringify({ results, pageErrors: errors }, null, 2) + '\n')
    await browser.close()
  }
})().catch(error => { console.error(error); process.exitCode = 1 })
