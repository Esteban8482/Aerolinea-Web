import { useCallback, useEffect, useState } from 'react'
import { api, ApiError } from '../api'
import CabinSeatMap, { formatSeatCode } from './CabinSeatMap'
import type { Silla, CheckInTicket } from '../types/flight'

export default function SeatManager({
  ticket,
  token,
  groupSeatIds = [],
  onChanged,
}: {
  ticket: CheckInTicket
  token?: string
  groupSeatIds?: number[]
  onChanged: () => void
}) {
  const [open, setOpen] = useState(false)
  const [seats, setSeats] = useState<Silla[]>([])
  const [loading, setLoading] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const eligible =
    ticket.estado === 'ACTIVO' &&
    ticket.vuelo.estado === 'PROGRAMADO' &&
    ticket.estado_checkin !== 'CONFIRMADO' &&
    ticket.numero_cambios_silla === 0 &&
    Date.now() < new Date(ticket.vuelo.salida_utc).getTime()

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      setSeats(await api.get(`/sales/flights/${ticket.vuelo.id}/seats/`))
    } catch {
      setError('No se pudo cargar el mapa gráfico de disponibilidad de sillas.')
    } finally {
      setLoading(false)
    }
  }, [ticket.vuelo.id])

  useEffect(() => {
    if (open) load()
  }, [open, load])

  async function change(seat: Silla) {
    setBusy(true)
    setError('')
    try {
      if (token) {
        await api.postWithHeaders(
          `/sales/check-in/tickets/${ticket.id}/seat/`,
          { seat_id: seat.id },
          { 'X-Checkin-Token': token }
        )
      } else {
        await api.post(`/sales/tickets/${ticket.id}/change-seat/`, { nueva_silla_id: seat.id })
      }
      setOpen(false)
      onChanged()
    } catch (e) {
      setError(
        e instanceof ApiError
          ? e.message
          : 'No se confirmó el cambio. Consulta tu silla antes de reintentar.'
      )
      await load()
    } finally {
      setBusy(false)
    }
  }

  return (
    <div style={{ marginTop: '0.5rem' }}>
      <p style={{ margin: '0 0 0.45rem', fontSize: '0.9rem' }}>
        Silla actual:{' '}
        <strong>
          #{ticket.silla.numero_silla} ({formatSeatCode(ticket.silla.numero_silla)})
        </strong>{' '}
        · {ticket.clase === 'PRIMERA_CLASE' ? 'Primera Clase' : 'Económica'}.{' '}
        {ticket.estado_checkin === 'CONFIRMADO'
          ? 'Check-in confirmado (silla bloqueada).'
          : ticket.numero_cambios_silla > 0
            ? 'Ya utilizaste tu cambio voluntario.'
            : 'Un cambio voluntario permitido antes del check-in.'}
      </p>
      {eligible && (
        <button
          type="button"
          className="btn btn--secondary btn--small"
          onClick={() => setOpen(!open)}
        >
          {open ? 'Ocultar mapa de cabina' : 'Cambiar silla en mapa del avión'}
        </button>
      )}
      {error && (
        <p role="alert" className="form-error" style={{ marginTop: '0.5rem' }}>
          {error}
        </p>
      )}
      {open && (
        <div style={{ marginTop: '0.85rem' }}>
          {loading ? (
            <p>Cargando cabina del avión…</p>
          ) : (
            <CabinSeatMap
              seats={seats}
              ticketClass={ticket.clase}
              currentSeatId={ticket.silla.id}
              groupSeatIds={groupSeatIds}
              disabled={!eligible}
              busy={busy}
              onConfirmSeat={change}
            />
          )}
        </div>
      )}
    </div>
  )
}
