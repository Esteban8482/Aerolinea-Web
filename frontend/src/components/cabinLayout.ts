import type { Silla, Vuelo } from '../types/flight'

type CabinSection = {
  cabin: Silla['clase']
  title: string
  groups: string[]
  firstRow: number
  lastRow: number
  count: number
  firstNumber: number
  lastNumber: number
}
export const CABIN_LAYOUTS: Record<
  Vuelo['tipo_vuelo'],
  { title: string; aisles: number; sections: CabinSection[] }
> = {
  NACIONAL: {
    title: 'Cabina nacional',
    aisles: 1,
    sections: [
      {
        cabin: 'PRIMERA_CLASE',
        title: 'Primera clase',
        groups: ['AC', 'DF'],
        firstRow: 1,
        lastRow: 7,
        count: 25,
        firstNumber: 1,
        lastNumber: 25,
      },
      {
        cabin: 'ECONOMICA',
        title: 'Económica',
        groups: ['ABC', 'DEF'],
        firstRow: 8,
        lastRow: 28,
        count: 125,
        firstNumber: 26,
        lastNumber: 150,
      },
    ],
  },
  INTERNACIONAL: {
    title: 'Cabina internacional',
    aisles: 2,
    sections: [
      {
        cabin: 'PRIMERA_CLASE',
        title: 'Primera clase',
        groups: ['AC', 'DG', 'HK'],
        firstRow: 1,
        lastRow: 9,
        count: 50,
        firstNumber: 1,
        lastNumber: 50,
      },
      {
        cabin: 'ECONOMICA',
        title: 'Económica',
        groups: ['ABC', 'DEG', 'HJK'],
        firstRow: 10,
        lastRow: 32,
        count: 200,
        firstNumber: 51,
        lastNumber: 250,
      },
    ],
  },
}

// Parse only the backend identity. Never derive a different identity from numero_silla.
export function cabinSeats(seats: Silla[], flightType: Vuelo['tipo_vuelo']) {
  const layout = CABIN_LAYOUTS[flightType]
  if (!layout) return null
  const positions = new Map<string, Silla>()
  const ids = new Set<number>()
  const numbers = new Set<number>()
  for (const seat of seats) {
    const section = layout.sections.find((s) => s.cabin === seat.clase)
    const match = /^(\d+)([A-Z])$/.exec(seat.codigo_silla || '')
    if (
      !section ||
      !match ||
      ids.has(seat.id) ||
      numbers.has(seat.numero_silla) ||
      positions.has(seat.codigo_silla)
    )
      return null
    const row = Number(match[1])
    if (
      `${row}${match[2]}` !== seat.codigo_silla ||
      !Number.isInteger(seat.id) ||
      seat.id <= 0 ||
      !Number.isInteger(seat.numero_silla) ||
      !['DISPONIBLE', 'RESERVADA', 'OCUPADA'].includes(seat.estado)
    )
      return null
    const letters = section.groups.join('')
    const column = letters.indexOf(match[2])
    const lastCount = section.count % letters.length || letters.length
    if (
      row < section.firstRow ||
      row > section.lastRow ||
      column < 0 ||
      (row === section.lastRow && column >= lastCount) ||
      seat.numero_silla < section.firstNumber ||
      seat.numero_silla > section.lastNumber
    )
      return null
    positions.set(seat.codigo_silla, seat)
    ids.add(seat.id)
    numbers.add(seat.numero_silla)
  }
  if (
    seats.length !== layout.sections.reduce((sum, s) => sum + s.count, 0) ||
    layout.sections.some(
      (s) => seats.filter((seat) => seat.clase === s.cabin).length !== s.count,
    )
  )
    return null
  return { layout, positions }
}
