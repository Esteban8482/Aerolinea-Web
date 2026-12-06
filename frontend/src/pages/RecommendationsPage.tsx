import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Calendar, Compass, Sparkles } from 'lucide-react'
import { api, ApiError } from '../api'
import BookingModal from '../components/BookingModal'
import type { Vuelo } from '../types/flight'

interface RecommendedFlight extends Vuelo {
  motivo: string
  fuente_recomendacion: 'HISTORIAL' | 'RECIENTES'
}

interface RecommendationsPageProps {
  session: {
    authenticated: boolean
    role: string | null
    is_email_verified: boolean
  }
}

export default function RecommendationsPage({ session }: RecommendationsPageProps) {
  const [items, setItems] = useState<RecommendedFlight[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [selectedFlight, setSelectedFlight] = useState<RecommendedFlight | null>(null)

  const load = useCallback(async () => {
    if (!session.authenticated || session.role !== 'CLIENTE') {
      setLoading(false)
      return
    }
    setLoading(true)
    setError('')
    try {
      const data: RecommendedFlight[] = await api.get('/flights/recommendations/')
      setItems(data)
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : 'No se pudieron cargar tus recomendaciones.'
      )
    } finally {
      setLoading(false)
    }
  }, [session.authenticated, session.role])

  useEffect(() => {
    load()
  }, [load])

  if (!session.authenticated) {
    return (
      <div className="page page--narrow">
        <div className="form-container">
          <h1 className="form-title">Acceso exclusivo para Clientes</h1>
          <p className="form-subtitle">
            Inicia sesión con tu cuenta de Cliente para consultar recomendaciones personalizadas de
            vuelos.
          </p>
          <Link to="/login?next=/recomendaciones" className="btn btn--primary btn--full">
            Iniciar sesión
          </Link>
        </div>
      </div>
    )
  }

  if (session.role !== 'CLIENTE') {
    return (
      <main className="commercial-wrap">
        <h1>Panel exclusivo para rol Cliente</h1>
        <p>
          Las recomendaciones de vuelos no están disponibles para cuentas Administradoras ni para el
          usuario ROOT.
        </p>
        <Link to="/" className="btn btn--primary">
          Volver al inicio
        </Link>
      </main>
    )
  }

  return (
    <main className="commercial-wrap">
      <div className="page-head">
        <div>
          <h1>
            <Compass size={26} aria-hidden="true" style={{ verticalAlign: 'middle' }} />{' '}
            Recomendaciones para usted
          </h1>
          <p>
            Opciones de viaje generadas a partir de tu historial de búsquedas y compras, o de las
            ofertas vigentes más recientes.
          </p>
        </div>
      </div>

      {notice && (
        <div className="alert alert--success" role="status" style={{ marginBottom: '1rem' }}>
          <span className="alert__body">{notice}</span>
        </div>
      )}
      {error && (
        <div className="alert alert--error" role="alert" style={{ marginBottom: '1rem' }}>
          <span className="alert__body">{error}</span>
        </div>
      )}

      {loading ? (
        <p role="status">Generando tus recomendaciones…</p>
      ) : error ? null : items.length === 0 ? (
        <div className="empty-state">
          <strong>No hay vuelos programados disponibles en este momento.</strong>
          <p>
            Los vuelos realizados o cancelados se retiran automáticamente de este panel. Consulta
            el buscador cuando se programen nuevos itinerarios.
          </p>
          <Link to="/vuelos" className="btn btn--primary">
            Ir a búsqueda de vuelos
          </Link>
        </div>
      ) : (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))',
            gap: '1.25rem',
          }}
        >
          {items.map((v) => {
            const unitCost = Number(v.precio_por_persona || v.precio_vigente_economica)
            const formatted = new Intl.NumberFormat('es-CO', {
              style: 'currency',
              currency: 'COP',
              maximumFractionDigits: 0,
            }).format(unitCost)

            return (
              <article
                key={v.id}
                className="card"
                style={{
                  padding: 0,
                  overflow: 'hidden',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                }}
              >
                <div>
                  <div style={{ position: 'relative', height: 150, background: '#1e1b4b' }}>
                    <img
                      src={v.imagen_url || '/destinations/generic.svg'}
                      alt={`${v.origen} a ${v.destino}`}
                      style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
                    />
                    <span
                      className={`tag tag--${v.tiene_promocion ? 'warning' : 'success'}`}
                      style={{ position: 'absolute', top: '0.75rem', left: '0.75rem' }}
                    >
                      <Sparkles size={13} aria-hidden="true" />{' '}
                      {v.tiene_promocion ? 'En promoción' : v.codigo_vuelo}
                    </span>
                  </div>

                  <div style={{ padding: '1.1rem' }}>
                    <div
                      style={{
                        fontSize: '0.78rem',
                        fontWeight: 600,
                        color: 'var(--color-primary)',
                        marginBottom: '0.3rem',
                      }}
                    >
                      {v.motivo}
                    </div>
                    <h2 style={{ margin: '0 0 0.4rem', fontSize: '1.15rem' }}>
                      {v.origen} → {v.destino}
                    </h2>
                    <p style={{ margin: 0, fontSize: '0.86rem', color: '#475569' }}>
                      <Calendar size={14} aria-hidden="true" style={{ verticalAlign: 'middle' }} />{' '}
                      Fecha: {v.fecha_salida} · Hora: {v.hora_salida.slice(0, 5)}
                    </p>
                  </div>
                </div>

                <div
                  style={{
                    padding: '0.9rem 1.1rem',
                    borderTop: '1px solid #e2e8f0',
                    background: '#f8fafc',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    gap: '0.6rem',
                  }}
                >
                  <div>
                    <span style={{ fontSize: '0.75rem', color: '#64748b', display: 'block' }}>
                      Costo por persona
                    </span>
                    <strong style={{ fontSize: '1.08rem', color: '#0f172a' }}>
                      {formatted} COP
                    </strong>
                  </div>

                  {session.is_email_verified ? (
                    <button
                      type="button"
                      className="btn btn--primary btn--small"
                      onClick={() => setSelectedFlight(v)}
                    >
                      Ver detalle y comprar
                    </button>
                  ) : (
                    <Link
                      to={`/vuelos?origen_id=${v.origen_id ?? ''}&destino_id=${v.destino_id ?? ''}&fecha_salida=${v.fecha_salida}&pasajeros=1`}
                      className="btn btn--primary btn--small"
                    >
                      Ver detalle
                    </Link>
                  )}
                </div>
              </article>
            )
          })}
        </div>
      )}

      {selectedFlight && (
        <BookingModal
          vuelo={selectedFlight}
          session={session}
          initialClase={
            selectedFlight.clase_aplicable === 'PRIMERA_CLASE' ? 'PRIMERA_CLASE' : 'ECONOMICA'
          }
          initialPasajeros={1}
          onClose={() => setSelectedFlight(null)}
          onSuccess={(msg) => {
            setSelectedFlight(null)
            setNotice(msg)
            load()
          }}
        />
      )}
    </main>
  )
}
