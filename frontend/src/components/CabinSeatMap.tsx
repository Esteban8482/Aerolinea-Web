import { useState } from 'react'
import { Dialog } from './UI'
import type { Silla } from '../types/flight'

const LETTERS = ['A', 'B', 'C', 'D', 'E', 'F'] as const

export function formatSeatCode(numeroSilla: number): string {
  const index = Math.max(0, numeroSilla - 1)
  const row = Math.floor(index / 6) + 1
  const letter = LETTERS[index % 6]
  return `${row}${letter}`
}

interface CabinSeatMapProps {
  seats: Silla[]
  ticketClass: 'PRIMERA_CLASE' | 'ECONOMICA'
  currentSeatId?: number | null
  groupSeatIds?: number[]
  reservedHoldCount?: number
  disabled?: boolean
  busy?: boolean
  onConfirmSeat: (seat: Silla) => Promise<void> | void
}

export default function CabinSeatMap({
  seats,
  ticketClass,
  currentSeatId = null,
  groupSeatIds = [],
  reservedHoldCount = 0,
  disabled = false,
  busy = false,
  onConfirmSeat,
}: CabinSeatMapProps) {
  const [candidate, setCandidate] = useState<Silla | null>(null)
  const sorted = [...seats].sort((a, b) => a.numero_silla - b.numero_silla)
  const firstClassSeats = sorted.filter((s) => s.clase === 'PRIMERA_CLASE')
  const economySeats = sorted.filter((s) => s.clase === 'ECONOMICA')
  const currentSeat = sorted.find((s) => s.id === currentSeatId) || null

  function chunkRows(zoneSeats: Silla[], rowOffset: number) {
    const rows: { rowNumber: number; slots: (Silla | null)[] }[] = []
    for (let i = 0; i < zoneSeats.length; i += 6) {
      const slice = zoneSeats.slice(i, i + 6)
      const padded: (Silla | null)[] = [...slice]
      while (padded.length < 6) padded.push(null)
      rows.push({ rowNumber: rowOffset + Math.floor(i / 6) + 1, slots: padded })
    }
    return rows
  }

  const firstRows = chunkRows(firstClassSeats, 0)
  const economyRows = chunkRows(economySeats, firstRows.length)

  function renderSeatButton(seat: Silla | null, colIdx: number, rowNumber: number) {
    const letter = LETTERS[colIdx]
    if (!seat) {
      return (
        <span
          key={`empty-${rowNumber}-${letter}`}
          style={{ width: '2.5rem', height: '2.4rem', display: 'inline-block' }}
          aria-hidden="true"
        />
      )
    }

    const isCurrent = seat.id === currentSeatId
    const isGroup = !isCurrent && groupSeatIds.includes(seat.id)
    const isSameClass = seat.clase === ticketClass
    const isAvailable = isSameClass && seat.estado === 'DISPONIBLE' && !isCurrent && !isGroup
    const canPick = isAvailable && !disabled && !busy

    let bg = '#fef3c7' // Otra clase / no disponible para reservar en esta tarifa
    let border = '#f59e0b'
    let color = '#92400e'
    let statusLabel = 'Otra clase (no disponible para tu tarifa)'

    if (isCurrent || isGroup) {
      bg = '#dbeafe'
      border = '#2563eb'
      color = '#1e3a8a'
      statusLabel = isCurrent ? 'Tu silla actual' : 'Asignada a esta reserva'
    } else if (!isSameClass) {
      bg = '#fef3c7'
      border = '#f59e0b'
      color = '#92400e'
    } else if (seat.estado !== 'DISPONIBLE') {
      bg = '#fee2e2'
      border = '#dc2626'
      color = '#991b1b'
      statusLabel = 'Asiento ya ocupado o reservado'
    } else {
      bg = '#dcfce7'
      border = seat.espacio_extra ? '#047857' : '#16a34a'
      color = '#14532d'
      statusLabel = seat.espacio_extra
        ? 'Disponible con espacio extra para las piernas'
        : 'Disponible para seleccionar'
    }

    return (
      <button
        key={seat.id}
        type="button"
        disabled={!canPick}
        onClick={() => setCandidate(seat)}
        title={`Silla #${seat.numero_silla} (${rowNumber}${letter}) — ${statusLabel}`}
        aria-label={`Silla ${seat.numero_silla} ubicación ${rowNumber}${letter}, ${statusLabel}`}
        style={{
          width: '2.55rem',
          height: '2.45rem',
          borderRadius: '0.4rem 0.4rem 0.25rem 0.25rem',
          border: `${seat.espacio_extra ? '2.5px' : '1.5px'} solid ${border}`,
          background: bg,
          color,
          fontWeight: 700,
          fontSize: '0.72rem',
          lineHeight: 1.05,
          cursor: canPick ? 'pointer' : 'not-allowed',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: seat.espacio_extra ? '0 0 0 2px rgba(16,185,129,0.22)' : 'none',
          padding: 0,
        }}
      >
        <span>{seat.numero_silla}</span>
        <span style={{ fontSize: '0.6rem', opacity: 0.85 }}>
          {letter}
          {seat.espacio_extra ? '+' : ''}
        </span>
      </button>
    )
  }

  function renderZone(
    title: string,
    zoneClass: 'PRIMERA_CLASE' | 'ECONOMICA',
    rows: { rowNumber: number; slots: (Silla | null)[] }[]
  ) {
    if (!rows.length) return null
    return (
      <div style={{ marginBottom: '1rem' }}>
        <div
          style={{
            background: zoneClass === 'PRIMERA_CLASE' ? '#1e1b4b' : '#0f766e',
            color: '#ffffff',
            fontSize: '0.78rem',
            fontWeight: 700,
            textAlign: 'center',
            padding: '0.3rem 0.6rem',
            borderRadius: '0.35rem',
            marginBottom: '0.55rem',
            letterSpacing: '0.03em',
          }}
        >
          {title} {zoneClass === ticketClass ? '· Tu clase adquirida' : ''}
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
          {rows.map(({ rowNumber, slots }) => (
            <div
              key={`row-${zoneClass}-${rowNumber}`}
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(3, 2.55rem) 2rem repeat(3, 2.55rem)',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '0.28rem',
              }}
            >
              {slots.slice(0, 3).map((s, idx) => renderSeatButton(s, idx, rowNumber))}
              <span
                style={{
                  textAlign: 'center',
                  fontSize: '0.72rem',
                  fontWeight: 600,
                  color: '#64748b',
                }}
              >
                {rowNumber}
              </span>
              {slots.slice(3, 6).map((s, idx) => renderSeatButton(s, idx + 3, rowNumber))}
            </div>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="cabin-seat-map" aria-label="Mapa gráfico interactivo de sillas del avión">
      {/* Leyenda gráfica requerida por RF-CHK-04 y enunciado */}
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          gap: '0.65rem 1rem',
          padding: '0.75rem',
          background: '#f8fafc',
          border: '1px solid #e2e8f0',
          borderRadius: '0.5rem',
          marginBottom: '1rem',
          fontSize: '0.78rem',
        }}
      >
        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
          <i style={{ width: 14, height: 14, borderRadius: 3, background: '#dcfce7', border: '1.5px solid #16a34a', display: 'inline-block' }} />
          Disponible
        </span>
        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
          <i style={{ width: 14, height: 14, borderRadius: 3, background: '#dcfce7', border: '2.5px solid #047857', display: 'inline-block' }} />
          Espacio extra (+)
        </span>
        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
          <i style={{ width: 14, height: 14, borderRadius: 3, background: '#dbeafe', border: '1.5px solid #2563eb', display: 'inline-block' }} />
          Tu silla / esta reserva
        </span>
        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
          <i style={{ width: 14, height: 14, borderRadius: 3, background: '#fee2e2', border: '1.5px solid #dc2626', display: 'inline-block' }} />
          Ocupado / reservado
        </span>
        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
          <i style={{ width: 14, height: 14, borderRadius: 3, background: '#fef3c7', border: '1.5px solid #f59e0b', display: 'inline-block' }} />
          No disponible (otra clase)
        </span>
        {reservedHoldCount > 0 && (
          <span style={{ color: '#475569', fontWeight: 600 }}>
            · Cupos retenidos en reservas sin silla numerada: {reservedHoldCount}
          </span>
        )}
      </div>

      {/* Fuselaje del avión */}
      <div
        style={{
          maxWidth: '380px',
          margin: '0 auto',
          background: '#ffffff',
          border: '2px solid #cbd5e1',
          borderRadius: '4.5rem 4.5rem 1rem 1rem',
          padding: '1.5rem 1rem 1.25rem',
          maxHeight: '420px',
          overflowY: 'auto',
          boxShadow: 'inset 0 2px 6px rgba(15, 23, 42, 0.04)',
        }}
      >
        <div
          style={{
            textAlign: 'center',
            fontSize: '0.72rem',
            fontWeight: 700,
            color: '#64748b',
            textTransform: 'uppercase',
            letterSpacing: '0.08em',
            marginBottom: '0.6rem',
          }}
        >
          ▲ Frente · Cabina del avión
        </div>
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(3, 2.55rem) 2rem repeat(3, 2.55rem)',
            justifyContent: 'center',
            gap: '0.28rem',
            marginBottom: '0.5rem',
            fontSize: '0.75rem',
            fontWeight: 700,
            color: '#475569',
            textAlign: 'center',
          }}
          aria-hidden="true"
        >
          <span>A</span>
          <span>B</span>
          <span>C</span>
          <span>Fila</span>
          <span>D</span>
          <span>E</span>
          <span>F</span>
        </div>

        {renderZone('Primera Clase', 'PRIMERA_CLASE', firstRows)}
        {renderZone('Clase Económica', 'ECONOMICA', economyRows)}
      </div>

      {candidate && (
        <Dialog
          title="Confirmar cambio de silla"
          onClose={() => setCandidate(null)}
          closeDisabled={busy}
        >
          <p>
            Solo se permite <strong>un único cambio voluntario</strong> de silla por tiquete y
            siempre antes de confirmar el check-in.
          </p>
          <div className="movement-summary">
            <span>Silla actual</span>
            <strong>
              {currentSeat
                ? `#${currentSeat.numero_silla} (${formatSeatCode(currentSeat.numero_silla)})`
                : 'Asignada en compra'}
            </strong>
          </div>
          <div className="movement-summary">
            <span>Nueva silla seleccionada</span>
            <strong>
              #{candidate.numero_silla} ({formatSeatCode(candidate.numero_silla)})
              {candidate.espacio_extra ? ' · Espacio extra' : ''}
            </strong>
          </div>
          <div className="form-actions">
            <button
              type="button"
              className="btn btn--primary"
              disabled={busy}
              onClick={async () => {
                const chosen = candidate
                await onConfirmSeat(chosen)
                setCandidate(null)
              }}
            >
              {busy ? 'Guardando silla…' : 'Confirmar cambio de silla'}
            </button>
            <button
              type="button"
              className="btn btn--secondary"
              disabled={busy}
              onClick={() => setCandidate(null)}
            >
              Cancelar
            </button>
          </div>
        </Dialog>
      )}
    </div>
  )
}
