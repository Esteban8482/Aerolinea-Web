// Existing Playwright runner; calendar, document and telephone regressions in the real frontend module.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
;(async () => {
  const browser = await chromium.launch({ headless: true })
  const page = await browser.newPage()
  try {
    await page.goto('http://127.0.0.1:5173')
    const results = await page.evaluate(async () => {
      const rules = await import('/src/bookingValidation.ts')
      const catalogues = { document_type: ['CC'], gender: ['F'] }
      const passenger = {
        documento: 'DOC-001',
        tipo_documento: 'CC',
        nombres: 'María José',
        apellidos: "D'Ávila",
        fecha_nacimiento: '1990-01-01',
        genero: 'F',
        telefono: '3001234567',
        correo: 'persona@example.invalid',
        nombre_contacto: 'Ana María',
        telefono_contacto: '3007654321',
      }
      return {
        valid:
          Object.keys(
            rules.validateTravellers([passenger], catalogues, '2026-12-07'),
          ).length === 0,
        invalidPhones: [
          '123456789',
          '12345678901',
          '+573001234567',
          '300 123 4567',
          '300-123-4567',
          '300123ABCD',
          '٣٠٠١٢٣٤٥٦٧',
        ].every((value) => !rules.validPhone(value)),
        optionalLeadingZero: rules.validPhone('0001234567'),
        age:
          rules.ageAt('2008-02-29', '2026-02-28') === 17 &&
          rules.ageAt('2008-02-29', '2026-03-01') === 18 &&
          rules.ageAt('2026-02-30', '2026-12-07') === -1,
        oldAndFuture:
          Boolean(
            rules.validateTravellers(
              [{ ...passenger, fecha_nacimiento: '1900-01-01' }],
              catalogues,
              '2026-12-07',
            )['0.fecha_nacimiento'],
          ) &&
          Boolean(
            rules.validateTravellers(
              [{ ...passenger, fecha_nacimiento: '2027-01-01' }],
              catalogues,
              '2026-12-07',
            )['0.fecha_nacimiento'],
          ),
        duplicateNormalizedDocument: Boolean(
          rules.validateTravellers(
            [passenger, { ...passenger, documento: 'ＤＯＣ-001' }],
            catalogues,
            '2026-12-07',
          )['1.documento'],
        ),
        namesAndControls:
          !rules.validPersonalName('12345') &&
          !rules.validPersonalName('Ana\nMaría') &&
          rules.validPersonalName("María-José D'Ávila"),
        document:
          rules.validPersonalDocument('AB / 012.3') &&
          !rules.validPersonalDocument('@@@'),
        email:
          rules.validEmail('persona@example.invalid') &&
          rules.validEmail('persona@[127.0.0.1]') &&
          !rules.validEmail('invalido'),
        groupSize:
          Boolean(rules.validateTravellers([], catalogues).group) &&
          Boolean(
            rules.validateTravellers(Array(6).fill(passenger), catalogues)
              .group,
          ),
      }
    })
    for (const [name, passed] of Object.entries(results))
      assert.equal(passed, true, name)
    console.log(
      'PASS frontend calendar, ages, names, control characters, documents, duplicate normalization, phones, emails and group size',
    )
  } finally {
    await browser.close()
  }
})().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
