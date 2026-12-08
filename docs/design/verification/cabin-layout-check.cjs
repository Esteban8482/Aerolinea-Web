// Existing Vite transform only; no new frontend testing framework.
const fs = require('node:fs')
const assert = require('node:assert/strict')
// Load the utility transformed by the running Vite instance, without a new compiler API.
;(async () => {
  const source = await (
    await fetch('http://localhost:5173/src/components/cabinLayout.ts')
  ).text()
  const utilities = await import(
    'data:text/javascript;base64,' + Buffer.from(source).toString('base64')
  )
  const fixtures = JSON.parse(fs.readFileSync('/tmp/alas-cabin-fixtures.json'))
  for (const [key, kind] of [
    ['domestic', 'NACIONAL'],
    ['international', 'INTERNACIONAL'],
  ]) {
    const response = await fetch(
      `http://localhost:5173/api/v1/sales/flights/${fixtures.flights[key].id}/seats/`,
    )
    assert(response.ok)
    const seats = await response.json()
    const accepted = utilities.cabinSeats(seats, kind)
    assert(accepted)
    const reversed = utilities.cabinSeats([...seats].reverse(), kind)
    assert(reversed)
    assert.deepEqual(
      [...accepted.positions.keys()].sort(),
      [...reversed.positions.keys()].sort(),
    )
    const changed = seats.map((s) => ({ ...s, estado: 'RESERVADA' }))
    assert(utilities.cabinSeats(changed, kind))
    assert.equal(utilities.cabinSeats(seats.slice(1), kind), null)
    for (const replacement of [
      { codigo_silla: '01A' },
      { codigo_silla: '1Z' },
      { codigo_silla: '999A' },
      { estado: 'UNKNOWN' },
      { id: -1 },
    ]) {
      const invalid = seats.map((s, i) =>
        i === 0 ? { ...s, ...replacement } : s,
      )
      assert.equal(utilities.cabinSeats(invalid, kind), null)
    }
    assert.equal(
      utilities.cabinSeats(
        seats.map((s, i) =>
          i === 1 ? { ...s, codigo_silla: seats[0].codigo_silla } : s,
        ),
        kind,
      ),
      null,
    )
    assert.equal(
      utilities.cabinSeats(
        seats.map((s, i) => (i === 1 ? { ...s, id: seats[0].id } : s)),
        kind,
      ),
      null,
    )
    assert.equal(
      utilities.cabinSeats(
        seats.map((s, i) => (i === 0 ? { ...s, clase: 'ECONOMICA' } : s)),
        kind,
      ),
      null,
    )
  }
  const file = '/tmp/alas-cabin-results.json',
    results = JSON.parse(fs.readFileSync(file))
  const item = {
    id: 'CAB-023',
    scenario:
      'Posiciones estables y rechazo explícito de inventario inconsistente',
    status: 'PASS',
    actual:
      'Utilidad frontend real acepta inventario de ambas API en orden inverso y estados distintos; rechaza sillas faltantes, códigos/PK duplicados, clase/fila/letra inválida, prefijo cero y estado desconocido. Sin cálculo alternativo de identidad.',
    evidence: null,
  }
  fs.writeFileSync(
    file,
    JSON.stringify([...results.filter((r) => r.id !== item.id), item], null, 2),
  )
  console.log('CAB-023 PASS: both actual inventories and invalid-record checks')
})().catch((e) => {
  console.error(e.message)
  process.exitCode = 1
})
