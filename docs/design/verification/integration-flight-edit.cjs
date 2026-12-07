// Run only against the isolated synthetic seed: this edits XX0003.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
;(async () => {
  const browser = await chromium.launch({ headless: true })
  const page = await browser.newPage()
  const errors = []
  page.on('pageerror', (error) => errors.push(error.message))
  try {
    const base = 'http://127.0.0.1:5173'
    await page.goto(base + '/login')
    await page.locator('#login-id').fill('admin@alas.com')
    await page.locator('#login-pass').fill('Admin12345!')
    await page
      .getByRole('button', { name: 'Iniciar sesión', exact: true })
      .click()
    await page.waitForURL((url) => url.pathname !== '/login')
    await page.goto(base + '/vuelos')
    await page
      .getByRole('row')
      .filter({ hasText: 'XX0003' })
      .getByRole('button', { name: 'Editar', exact: true })
      .click()
    await page.locator('#edit-hora').waitFor()
    assert(
      (
        await page
          .locator('input:disabled')
          .evaluateAll((nodes) => nodes.map((node) => node.value))
      ).some((value) => value.includes('Bogotá → Madrid')),
    )
    const oldTime = await page.locator('#edit-hora').inputValue()
    await page
      .locator('#edit-hora')
      .fill(oldTime === '21:00' ? '20:00' : '21:00')
    await page
      .locator('#edit-motivo')
      .fill('Ajuste de horario para verificación local con datos sintéticos.')
    await page
      .getByRole('button', { name: 'Guardar cambios', exact: true })
      .click()
    await page
      .getByRole('dialog')
      .getByText('XX0003 · Bogotá → Madrid', { exact: true })
      .waitFor()
    const updated = page.waitForResponse(
      (response) =>
        response.url().includes('/flights/') &&
        response.request().method() === 'PATCH',
    )
    await page
      .getByRole('button', { name: 'Confirmar modificación', exact: true })
      .click()
    const response = await updated
    assert.equal(response.status(), 200)
    const flight = await response.json()
    await page
      .getByText(
        `¡Vuelo editado exitosamente! Llegada recalculada: ${flight.fecha_llegada} a las ${flight.hora_llegada} (hora local de destino).`,
        { exact: true },
      )
      .waitFor()
    assert.deepEqual(errors, [])
    console.log(
      'PASS flight editor shows nested route and confirmed recalculated arrival without undefined values',
    )
  } finally {
    await browser.close()
  }
})().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
