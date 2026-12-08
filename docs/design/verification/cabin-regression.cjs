const q = require('./qa-helpers.cjs')
const accounts = JSON.parse(q.fs.readFileSync('/tmp/alas-qa-private.json'))
const fixtureFile = '/tmp/alas-cabin-fixtures.json'
const d = JSON.parse(q.fs.readFileSync(fixtureFile))
d.changes = d.changes || {}
const resultFile = '/tmp/alas-cabin-results.json'
const results = q.fs.existsSync(resultFile)
  ? JSON.parse(q.fs.readFileSync(resultFile))
  : []
async function run(id, scenario, action, evidence = null) {
  const row = { id, scenario, status: 'PASS', actual: '', evidence }
  try {
    row.actual =
      (await action()) || 'Comprobado mediante interfaz y respuestas reales.'
  } catch (e) {
    row.status = 'FAIL'
    row.actual = e.message.split('\n')[0]
  }
  const index = results.findIndex((r) => r.id === id)
  if (index < 0) results.push(row)
  else results[index] = row
  q.fs.writeFileSync(resultFile, JSON.stringify(results, null, 2))
  console.log(JSON.stringify(row))
  if (row.status === 'FAIL') throw new Error(id)
}
const persist = () => q.fs.writeFileSync(fixtureFile, JSON.stringify(d))
const ticket = (key, document) =>
  d.purchases[key].tiquetes.find((t) => t.viajero.documento === document)
const domestic = ticket('domestic', 'CAB-DOMESTIC-0'),
  guestTicket = ticket('domestic', 'CAB-DOMESTIC-1'),
  international = d.purchases.international.tiquetes[0]
async function openMap(page, key, target) {
  await page.goto(q.base + '/mis-viajes')
  const card = page
    .locator('article')
    .filter({ hasText: d.purchases[key].localizador })
  await card.waitFor()
  const index = d.purchases[key].tiquetes.findIndex((t) => t.id === target.id)
  await card
    .getByRole('button', { name: 'Cambiar silla', exact: true })
    .nth(index)
    .click()
  await page.locator('.aircraft-seat').first().waitFor()
}
async function capture(page, name) {
  await page
    .getByRole('dialog')
    .last()
    .screenshot({
      path: q.path.join(q.root, 'docs/qa/evidence', name + '.png'),
    })
}
function zone(page, first) {
  return page.locator(
    first
      ? '.aircraft-section--first'
      : '.aircraft-section:not(.aircraft-section--first)',
  )
}
async function rowCodes(page, first, row) {
  return zone(page, first)
    .locator(`[data-row="${row}"] .aircraft-seat strong`)
    .allTextContents()
}
async function viewportChecks(page) {
  const rows = []
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 1000 })
    await page.waitForTimeout(150)
    const m = await page.evaluate(() => ({
      width: innerWidth,
      scroll: document.documentElement.scrollWidth,
      buttons: [...document.querySelectorAll('.aircraft-seat')].map((b) => {
        const r = b.getBoundingClientRect()
        const label = b.querySelector('strong')
        return {
          w: r.width,
          h: r.height,
          fits: label.scrollWidth <= label.clientWidth + 1,
        }
      }),
    }))
    q.assert(m.scroll <= m.width + 1)
    q.assert(m.buttons.every((b) => b.w >= 44 && b.h >= 48 && b.fits))
    const last = page.locator('.aircraft-seat').last()
    await last.scrollIntoViewIfNeeded()
    q.assert(await last.isVisible())
    rows.push(width)
  }
  await page.setViewportSize({ width: 1440, height: 1000 })
  return rows
}
async function change(page, key, target, caseId) {
  await run(
    caseId,
    `Cambio autenticado ${key} con PK real y código coherente`,
    async () => {
      const current = page.locator(
        '.aircraft-seat.aircraft-seat--current strong',
      )
      q.assert.equal(await current.innerText(), target.silla.codigo_silla)
      const available = page
        .locator('.aircraft-seat.aircraft-seat--available:not(:disabled)')
        .first()
      const code = await available.getAttribute('data-seat-code'),
        id = Number(await available.getAttribute('data-seat-id'))
      await available.click()
      const confirm = page.getByRole('dialog').last()
      q.assert((await confirm.innerText()).includes(code))
      q.assert((await confirm.innerText()).includes(target.silla.codigo_silla))
      if (key === 'international')
        await capture(page, 'cabin-selection-confirmation')
      const pending = page.waitForResponse(
        (r) =>
          r.url().endsWith(`/tickets/${target.id}/change-seat/`) &&
          r.request().method() === 'POST',
      )
      await confirm
        .getByRole('button', { name: 'Confirmar cambio de silla', exact: true })
        .click()
      const response = await pending
      q.assert.equal(response.status(), 200)
      q.assert.deepEqual(response.request().postDataJSON(), {
        nueva_silla_id: id,
      })
      const updated = await response.json()
      q.assert.equal(updated.silla.codigo_silla, code)
      d.changes[key] = {
        ticketId: target.id,
        seatId: id,
        number: updated.silla.numero_silla,
        code,
      }
      persist()
      await page
        .getByText(`¡Silla actualizada a ${code}!`, { exact: true })
        .waitFor()
      return `${target.silla.codigo_silla} → ${code}; petición por PK ${id}, código devuelto por backend y confirmado en UI.`
    },
  )
}
async function download(page, name) {
  const waiting = page.waitForEvent('download')
  await page
    .getByRole('button', { name: 'Descargar pasabordo PDF', exact: true })
    .first()
    .click()
  await (
    await waiting
  ).saveAs(q.path.join(q.root, 'docs/qa/evidence', name + '.pdf'))
}
;(async () => {
  const { browser, page } = await q.launch()
  try {
    await q.login(
      page,
      'CLIENTE',
      accounts.email,
      accounts.passwordA || accounts.password,
    )
    // Refresh initial serialization to include the additive authoritative identity.
    for (const key of ['domestic', 'international']) {
      const response = await page.request.get(
        q.base + `/api/v1/sales/purchases/${d.purchases[key].id}/`,
      )
      q.assert(response.ok())
      d.purchases[key] = await response.json()
    }
    persist()
    Object.assign(domestic, ticket('domestic', 'CAB-DOMESTIC-0'))
    Object.assign(guestTicket, ticket('domestic', 'CAB-DOMESTIC-1'))
    Object.assign(international, d.purchases.international.tiquetes[0])
    await run(
      'CAB-001',
      'Abrir mapa nacional desde un tiquete existente',
      async () => {
        await openMap(page, 'domestic', domestic)
        await page.getByText('Cabina nacional', { exact: true }).waitFor()
        await capture(page, 'cabin-domestic')
      },
      'evidence/cabin-domestic.png',
    )
    await run(
      'CAB-002',
      'Primera nacional 2-2, 25 sillas y fila parcial 7A',
      async () => {
        q.assert.equal(
          await zone(page, true).locator('.aircraft-seat').count(),
          25,
        )
        q.assert.deepEqual(await rowCodes(page, true, 1), [
          '1A',
          '1C',
          '1D',
          '1F',
        ])
        q.assert.deepEqual(await rowCodes(page, true, 7), ['7A'])
      },
    )
    await run(
      'CAB-003',
      'Económica nacional 3-3, 125 sillas y última 28E',
      async () => {
        q.assert.equal(
          await zone(page, false).locator('.aircraft-seat').count(),
          125,
        )
        q.assert.deepEqual(await rowCodes(page, false, 8), [
          '8A',
          '8B',
          '8C',
          '8D',
          '8E',
          '8F',
        ])
        q.assert.deepEqual(await rowCodes(page, false, 28), [
          '28A',
          '28B',
          '28C',
          '28D',
          '28E',
        ])
        await zone(page, false)
          .locator('[data-row="8"]')
          .scrollIntoViewIfNeeded()
        await capture(page, 'cabin-domestic-economy')
      },
      'evidence/cabin-domestic-economy.png',
    )
    await run(
      'CAB-004',
      '150 posiciones nacionales únicas, sin sillas inventadas',
      async () => {
        const ids = await page
          .locator('.aircraft-seat')
          .evaluateAll((nodes) => nodes.map((n) => n.dataset.seatId))
        q.assert.equal(ids.length, 150)
        q.assert.equal(new Set(ids).size, 150)
      },
    )
    await run(
      'CAB-009',
      'Silla actual y sillas del grupo identificadas y deshabilitadas',
      async () => {
        q.assert.equal(
          await page
            .locator('.aircraft-seat.aircraft-seat--current strong')
            .innerText(),
          domestic.silla.codigo_silla,
        )
        q.assert(
          await page
            .locator('.aircraft-seat.aircraft-seat--current')
            .isDisabled(),
        )
        q.assert(
          (await page.locator('.aircraft-seat.aircraft-seat--group').count()) >
            0,
        )
        q.assert(
          await page
            .locator('.aircraft-seat.aircraft-seat--group')
            .first()
            .isDisabled(),
        )
      },
    )
    await run(
      'CAB-010',
      'Ocupadas deshabilitadas y cupo retenido sin silla numerada',
      async () => {
        const occupied = page.locator('.aircraft-seat.aircraft-seat--occupied')
        q.assert((await occupied.count()) > 0)
        q.assert.equal(
          await occupied.evaluateAll(
            (nodes) => nodes.filter((n) => !n.disabled).length,
          ),
          0,
        )
        await page
          .getByText('Cupos retenidos en reservas sin silla numerada: 1', {
            exact: true,
          })
          .waitFor()
        return 'Ocupadas no seleccionables y reserva real retiene un cupo sin silla asignada. Estado numerado RESERVADA cubierto adicionalmente en pruebas aisladas; no se inventaron sillas para la reserva.'
      },
    )
    await run('CAB-011', 'Otra clase no seleccionable', async () => {
      const other = page.locator('.aircraft-seat.aircraft-seat--other')
      q.assert.equal(await other.count(), 25)
      q.assert.equal(
        await other.evaluateAll(
          (nodes) => nodes.filter((n) => !n.disabled).length,
        ),
        0,
      )
    })
    const domesticWidths = await viewportChecks(page)
    await page
      .getByRole('dialog')
      .first()
      .getByRole('button', { name: 'Cerrar diálogo', exact: true })
      .first()
      .click()
    await run(
      'CAB-005',
      'Abrir mapa internacional con fuselaje ancho y dos pasillos',
      async () => {
        await openMap(page, 'international', international)
        await page.getByText('Cabina internacional', { exact: true }).waitFor()
        await capture(page, 'cabin-international')
      },
      'evidence/cabin-international.png',
    )
    await run(
      'CAB-006',
      'Primera internacional 2-2-2 y 50 posiciones',
      async () => {
        q.assert.equal(
          await zone(page, true).locator('.aircraft-seat').count(),
          50,
        )
        q.assert.deepEqual(await rowCodes(page, true, 1), [
          '1A',
          '1C',
          '1D',
          '1G',
          '1H',
          '1K',
        ])
        q.assert.deepEqual(await rowCodes(page, true, 9), ['9A', '9C'])
      },
    )
    await run(
      'CAB-007',
      'Económica internacional 3-3-3 y 200 posiciones',
      async () => {
        q.assert.equal(
          await zone(page, false).locator('.aircraft-seat').count(),
          200,
        )
        q.assert.deepEqual(await rowCodes(page, false, 10), [
          '10A',
          '10B',
          '10C',
          '10D',
          '10E',
          '10G',
          '10H',
          '10J',
          '10K',
        ])
        q.assert.deepEqual(await rowCodes(page, false, 32), ['32A', '32B'])
        await zone(page, false)
          .locator('[data-row="10"]')
          .scrollIntoViewIfNeeded()
        await capture(page, 'cabin-international-economy')
      },
      'evidence/cabin-international-economy.png',
    )
    await run('CAB-008', '250 posiciones internacionales únicas', async () => {
      const codes = await page
        .locator('.aircraft-seat strong')
        .allTextContents()
      q.assert.equal(codes.length, 250)
      q.assert.equal(new Set(codes).size, 250)
    })
    await run(
      'CAB-020',
      'Ambas cabinas utilizables a 1440, 768 y 390 px',
      async () => {
        const widths = await viewportChecks(page)
        await page.setViewportSize({ width: 390, height: 1000 })
        await zone(page, false)
          .locator('[data-row="10"]')
          .scrollIntoViewIfNeeded()
        await page.locator('.aircraft-viewport').evaluate((e) => {
          e.scrollLeft = e.scrollWidth
        })
        await capture(page, 'cabin-international-mobile')
        await page.setViewportSize({ width: 1440, height: 1000 })
        return `Nacional ${domesticWidths}; internacional ${widths}; sin overflow global, botones ≥44×48 px, etiquetas completas y última fila accesible. Scroll lateral limitado al mapa.`
      },
      'evidence/cabin-international-mobile.png',
    )
    await change(page, 'international', international, 'CAB-013')
    await openMap(page, 'domestic', domestic)
    await change(page, 'domestic', domestic, 'CAB-012')
    await run(
      'CAB-015',
      'Historial muestra los códigos devueltos por backend',
      async () => {
        await page.goto(q.base + '/mis-viajes')
        for (const key of ['domestic', 'international']) {
          const card = page
            .locator('article')
            .filter({ hasText: d.purchases[key].localizador })
          await card
            .getByText('Silla ' + d.changes[key].code, { exact: true })
            .waitFor()
        }
        await page.screenshot({
          path: q.path.join(
            q.root,
            'docs/qa/evidence/cabin-updated-history.png',
          ),
          fullPage: false,
        })
        return (
          'Historial persistente: ' +
          d.changes.domestic.code +
          ' y ' +
          d.changes.international.code
        )
      },
      'evidence/cabin-updated-history.png',
    )
    await page.goto(q.base + '/check-in')
    await page
      .locator('select')
      .first()
      .locator('option')
      .filter({ hasText: d.purchases.domestic.localizador })
      .waitFor({ state: 'attached' })
    await page
      .locator('select')
      .first()
      .selectOption(d.purchases.domestic.id + ':' + d.flights.domestic.id)
    await run(
      'CAB-016',
      'Check-in autenticado muestra la misma silla vigente',
      async () => {
        await page
          .getByText('Silla actual: ' + d.changes.domestic.code, {
            exact: false,
          })
          .waitFor()
        q.assert(
          (await page.locator('body').innerText()).includes(
            'Silla ' + d.changes.domestic.code + ' ·',
          ),
        )
      },
    )
    await run(
      'CAB-018',
      'Un cambio voluntario consumido impide otro',
      async () => {
        const card = page
          .locator('.journey-ticket')
          .filter({ hasText: domestic.codigo_tiquete })
        await card
          .getByText('Ya utilizaste tu cambio voluntario.', { exact: false })
          .waitFor()
        q.assert.equal(
          await card
            .getByRole('button', {
              name: 'Cambiar silla en mapa del avión',
              exact: true,
            })
            .count(),
          0,
        )
      },
    )
    const guestContext = await browser.newContext({
      viewport: { width: 1440, height: 1000 },
      acceptDownloads: true,
    })
    const guest = await guestContext.newPage()
    guest.setDefaultTimeout(15000)
    await guest.goto(q.base + '/check-in')
    await guest.locator('#guest-locator').fill(d.purchases.domestic.localizador)
    await guest
      .getByLabel('Tipo de documento', { exact: true })
      .selectOption('TI')
    await guest.locator('#guest-document').fill(guestTicket.viajero.documento)
    await guest.locator('#guest-email').fill(guestTicket.viajero.correo)
    const offset = q.mailOffset()
    await guest
      .getByRole('button', { name: 'Enviar enlace seguro', exact: true })
      .click()
    await guest
      .getByText(/Si los datos corresponden/)
      .first()
      .waitFor()
    const mail = await q.mail(guestTicket.viajero.correo, 'check-in', offset)
    const link = mail.match(
      /http:\/\/localhost:5173\/check-in#token=[A-Za-z0-9_-]+/,
    )[0]
    q.fs.writeFileSync('/tmp/alas-cabin-private.json', JSON.stringify({ link }))
    await guest.goto(link)
    await guest.getByText(guestTicket.codigo_tiquete, { exact: true }).waitFor()
    await run(
      'CAB-014',
      'Invitado cambia solo su silla y conserva código autorizado',
      async () => {
        q.assert.equal(await guest.locator('.journey-ticket').count(), 1)
        await guest
          .getByRole('button', {
            name: 'Cambiar silla en mapa del avión',
            exact: true,
          })
          .click()
        const available = guest
          .locator('.aircraft-seat.aircraft-seat--available:not(:disabled)')
          .first()
        await available.waitFor()
        const code = await available.getAttribute('data-seat-code'),
          id = Number(await available.getAttribute('data-seat-id'))
        await available.click()
        const dialog = guest.getByRole('dialog')
        q.assert((await dialog.innerText()).includes(code))
        const waiting = guest.waitForResponse(
          (r) =>
            r.url().endsWith(`/check-in/tickets/${guestTicket.id}/seat/`) &&
            r.request().method() === 'POST',
        )
        await dialog
          .getByRole('button', {
            name: 'Confirmar cambio de silla',
            exact: true,
          })
          .click()
        const response = await waiting
        q.assert.equal(response.status(), 200)
        q.assert.deepEqual(response.request().postDataJSON(), { seat_id: id })
        await guest
          .getByText('Silla actual: ' + code, { exact: false })
          .waitFor()
        d.changes.guest = { ticketId: guestTicket.id, seatId: id, code }
        persist()
        return (
          'Invitado autorizado: silla ' + code + ', petición con PK ' + id + '.'
        )
      },
    )
    await guest.locator('input[type=checkbox]').check()
    await guest
      .getByRole('button', { name: 'Confirmar check-in (1)', exact: true })
      .click()
    await guest
      .getByRole('button', { name: 'Descargar pasabordo PDF', exact: true })
      .waitFor()
    await download(guest, 'cabin-guest-boarding')
    await run(
      'CAB-017',
      'PDF reales tras cambios de silla, nacional/internacional/invitado',
      async () => {
        for (const key of ['domestic', 'international']) {
          await page.goto(q.base + '/check-in')
          await page
            .locator('select')
            .first()
            .locator('option')
            .filter({ hasText: d.purchases[key].localizador })
            .waitFor({ state: 'attached' })
          await page
            .locator('select')
            .first()
            .selectOption(d.purchases[key].id + ':' + d.flights[key].id)
          const boxes = page.locator('input[type=checkbox]:not(:disabled)')
          for (let i = 0, n = await boxes.count(); i < n; i++)
            await boxes.nth(i).check()
          const count = await boxes.count()
          if (count)
            await page
              .getByRole('button', {
                name: `Confirmar check-in (${count})`,
                exact: true,
              })
              .click()
          await page
            .getByRole('button', {
              name: 'Descargar pasabordo PDF',
              exact: true,
            })
            .first()
            .waitFor()
          if (key === 'domestic') {
            const article = page
              .locator('.journey-ticket')
              .filter({ hasText: domestic.codigo_tiquete })
            const waiting = page.waitForEvent('download')
            await article
              .getByRole('button', {
                name: 'Descargar pasabordo PDF',
                exact: true,
              })
              .click()
            await (
              await waiting
            ).saveAs(
              q.path.join(
                q.root,
                'docs/qa/evidence/cabin-domestic-boarding.pdf',
              ),
            )
          } else await download(page, 'cabin-international-boarding')
        }
        return 'Tres PDF descargados; comparación de texto e inspección visual se añaden en CAB-022.'
      },
      'evidence/cabin-domestic-boarding.pdf',
    )
    await run(
      'CAB-019',
      'Check-in confirmado bloquea cambios posteriores',
      async () => {
        q.assert.equal(
          await page
            .getByRole('button', {
              name: 'Cambiar silla en mapa del avión',
              exact: true,
            })
            .count(),
          0,
        )
        await guest
          .getByText('Check-in confirmado (silla bloqueada).', { exact: false })
          .waitFor()
        q.assert.equal(
          await guest
            .getByRole('button', {
              name: 'Cambiar silla en mapa del avión',
              exact: true,
            })
            .count(),
          0,
        )
      },
    )
    await run(
      'CAB-021',
      'Compatibilidad con compra previa y números/PK conservados',
      async () => {
        const old = JSON.parse(q.fs.readFileSync('/tmp/alas-qa-records.json'))
          .purchases.roundDirect
        const response = await page.request.get(
          q.base + `/api/v1/sales/purchases/${old.id}/`,
        )
        q.assert(response.ok())
        const current = await response.json()
        for (const previous of old.tiquetes) {
          const same = current.tiquetes.find((t) => t.id === previous.id)
          q.assert.equal(same.silla.id, previous.silla.id)
          q.assert.equal(same.silla.numero_silla, previous.silla.numero_silla)
          q.assert(same.silla.codigo_silla)
        }
        return 'Compra anterior J4N0F8: mismos tiquetes, PK y números; nuevo código calculado sin recrear inventario.'
      },
    )
    await guestContext.close()
  } finally {
    await browser.close()
  }
})().catch((e) => {
  console.error(e.message.replace(/#token=[^\s]+/g, '#token=[omitido]'))
  process.exitCode = 1
})
