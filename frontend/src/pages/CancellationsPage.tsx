import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { Dialog } from '../components/UI'
import { api, ApiError } from '../api'
import type { Tiquete, Vuelo } from '../types/flight'
export interface Resolution { cause: string; refund_preview?: { version: string; total: string; currency: string; includes_related_return: boolean; segments: {flight_id:number; flight:string;route:string; amount:string; passengers:{ticket_id:number;name:string;amount:string}[]}[] }; id: number; locator: string; purchaser_id: number; status: 'PENDING' | 'RELOCATED' | 'REFUNDED'; flight: Vuelo; destination: Vuelo | null; tickets: Tiquete[]; alternatives?: Vuelo[]; resolved_at: string | null; refunded_amount: string }
export const resolutionLabels = { PENDING: 'Pendiente', RELOCATED: 'Reubicado', REFUNDED: 'Reembolsado' }
export default function CancellationsPage({ session }: { session: { authenticated: boolean; role: string | null } }) {
  const { id } = useParams()
  const [rows, setRows] = useState<Resolution[]>([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [review, setReview] = useState<{row:Resolution; flight?:Vuelo} | null>(null)
  const [busy, setBusy] = useState(false)
  const load = useCallback(async () => {
    if (!session.authenticated || session.role !== 'CLIENTE') { setLoading(false); return }
    setLoading(true)
    try { const data = await api.get(`/sales/cancellations/${id ? id + '/' : ''}`); setRows(id ? [data] : data); setError('') } catch (e) { setError(e instanceof ApiError ? e.message : 'No se pudo consultar la cancelación.') } finally { setLoading(false) }
  }, [id, session.authenticated, session.role])
  useEffect(() => { load() }, [load])
  async function decide(row: Resolution, flight?: Vuelo) {
    if (busy || (!flight && !row.refund_preview?.version)) return
    setBusy(true); setError('')
    try { await api.post(`/sales/cancellations/${row.id}/`, { decision: flight ? 'RELOCATE' : 'REFUND', destination_id: flight?.id, confirmed: true, preview_version: flight ? undefined : row.refund_preview?.version }); await load() } catch (e) { const message = e instanceof ApiError ? e.message : 'No se confirmó el resultado. Consulta o reintenta la misma decisión.'; await load(); setError(message) } finally { setBusy(false); setReview(null) }
  }
  if (!session.authenticated) return <main className="page"><h1>Gestionar cancelación</h1><p>Inicia sesión con la cuenta que realizó la compra.</p><Link to={`/login?next=${encodeURIComponent('/cancelaciones' + (id ? '/' + id : ''))}`}>Iniciar sesión</Link></main>
  if (session.role !== 'CLIENTE') return <main className="page">Esta gestión corresponde al comprador.</main>
  return <main className="page"><h1>Cambios y cancelaciones de vuelos</h1><p>Lamentamos los inconvenientes ocasionados. Selecciona la alternativa que mejor se adapte a tus necesidades.</p>
    {review && <Dialog title={review.flight ? 'Confirmar reubicación' : 'Confirmar reembolso'} closeDisabled={busy} onClose={() => setReview(null)}>
      <p>{review.row.locator} · {review.row.flight.codigo_vuelo}</p>
      {review.flight ? <p>El grupo completo viajará en {review.flight.codigo_vuelo} sin cargo adicional.</p> : <>
        {review.row.refund_preview?.segments.map(segment => <section key={segment.flight_id}><h3>{segment.flight} · {segment.route}</h3>
          {segment.passengers.map(p => <p key={p.ticket_id}>{p.name} · ${p.amount} COP</p>)}<strong>Subtotal ${segment.amount} COP</strong></section>)}
        {review.row.refund_preview?.includes_related_return && <p>También se cancelará y reembolsará el regreso asociado.</p>}
        <p>Se cancelarán los tiquetes indicados y se acreditarán ${review.row.refund_preview?.total} COP a tu billetera. Esta decisión es definitiva.</p>
      </>}
      <button className="btn btn--primary" disabled={busy || (!review.flight && !review.row.refund_preview?.version)} onClick={() => decide(review.row,review.flight)}>Confirmar decisión</button>
    </Dialog>}
    {error && <p role="alert" className="alert alert--error">{error}</p>}{loading && <p role="status">Consultando…</p>}
    {!loading && !error && !rows.length && <p>No tienes cancelaciones pendientes o resueltas.</p>}
    {rows.map(row => <section className="form-container" key={row.id}><h2>{row.locator} · {row.flight.codigo_vuelo}</h2><p>{row.cause === 'RESCHEDULING' ? 'El horario de tu vuelo cambió. Tu itinerario necesita una modificación porque los horarios de ida y regreso son incompatibles.' : 'Tu vuelo fue cancelado.'}</p><p>{row.flight.origen} → {row.flight.destino} · {resolutionLabels[row.status]}</p>
      <ul>{row.tickets.map(t => <li key={t.id}>{t.viajero.nombres} {t.viajero.apellidos} — {t.clase === 'ECONOMICA' ? 'Económica' : 'Primera clase'} — pagado ${t.precio_pagado} COP</li>)}</ul>
      {!id && <Link className="btn btn--primary" to={`/cancelaciones/${row.id}`}>Gestionar / consultar resolución</Link>}
      {id && row.status === 'PENDING' && <><h3>Alternativas sin cargo adicional</h3><p>El grupo completo conserva su clase e importe original.</p>
        {!row.alternatives?.length && <p>No hay alternativas compatibles disponibles. Puedes solicitar el reembolso.</p>}
        {row.alternatives?.map(f => <article key={f.id} className="journey-ticket"><div><strong>{f.codigo_vuelo} · {f.origen} → {f.destino}</strong><p>Salida {f.fecha_salida} a las {f.hora_salida.slice(0, 5)} (hora local de origen) · Llegada {f.fecha_llegada} a las {f.hora_llegada.slice(0, 5)} (hora local de destino)</p><p>Duración: {f.tiempo_vuelo_min} min · Cupos económica: {f.cupos_disponibles_economica}, primera: {f.cupos_disponibles_primera}</p><button className="btn btn--primary" disabled={busy} onClick={() => setReview({row,flight:f})}>Seleccionar reubicación sin cargo</button></div></article>)}
        <button className="btn btn--secondary" disabled={busy || !row.refund_preview?.version} onClick={() => setReview({row})}>Solicitar reembolso · ${row.refund_preview?.total} COP</button></>}
      {row.destination && <p>Reubicación confirmada: {row.destination.codigo_vuelo} · salida {row.destination.fecha_salida} a las {row.destination.hora_salida.slice(0, 5)} (hora local de origen). Consulta los nuevos tiquetes en tu perfil.</p>}
      {row.status === 'REFUNDED' && <p>Reembolso confirmado: ${row.refunded_amount} COP.</p>}
    </section>)}<Link to="/perfil">Volver al perfil</Link>
  </main>
}
