import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Bell, Calendar, Newspaper, Sparkles, Tag } from 'lucide-react'
import { api, ApiError } from '../api'
import BookingModal from '../components/BookingModal'
import type { PerfilUsuario, Vuelo } from '../types/flight'

interface NewsItem {
  id: number
  vuelo: number
  vuelo_detalle: Vuelo
  titulo: string
  contenido: string
  tipo: string
  imagen_url: string
  es_promocion: boolean
  promocion_clase: 'ECONOMICA' | 'PRIMERA_CLASE' | null
  promocion_precio: string | null
  promocion_vigente_hasta: string | null
  creada_en: string
}

interface NewsPageProps {
  session: {
    authenticated: boolean
    role: string | null
    is_email_verified: boolean
  }
}

export default function NewsPage({ session }: NewsPageProps) {
  const [categoria, setCategoria] = useState<'TODAS' | 'VUELOS' | 'PROMOCIONES'>('TODAS')
  const [items, setItems] = useState<NewsItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [subscribed, setSubscribed] = useState<boolean | null>(null)
  const [subscriptionError, setSubscriptionError] = useState('')
  const [subBusy, setSubBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [bookingTarget, setBookingTarget] = useState<{
    vuelo: Vuelo
    clase: 'ECONOMICA' | 'PRIMERA_CLASE'
  } | null>(null)

  const loadNews = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const qs = categoria === 'TODAS' ? '' : `?categoria=${categoria}`
      const data = await api.get(`/sales/flight-news/${qs}`)
      setItems(data.results || [])
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'No fue posible cargar las noticias vigentes.')
    } finally {
      setLoading(false)
    }
  }, [categoria])

  useEffect(() => {
    loadNews()
  }, [loadNews])

  useEffect(() => {
    let active = true
    setSubscribed(null)
    setSubscriptionError('')
    if (session.authenticated && session.role !== 'ROOT') {
      api
        .get('/auth/profile/')
        .then((prof: PerfilUsuario) => {
          if (active) setSubscribed(Boolean(prof.news_subscribed))
        })
        .catch((err) => {
          if (!active) return
          setSubscriptionError(
            err instanceof ApiError
              ? err.message
              : 'No fue posible consultar el estado de tu suscripción.'
          )
        })
    } else {
      setSubscribed(null)
    }
    return () => {
      active = false
    }
  }, [session.authenticated, session.role])

  async function toggleSubscription() {
    if (subscribed === null) return
    setSubBusy(true)
    setNotice('')
    setSubscriptionError('')
    try {
      const next = !subscribed
      const updated: PerfilUsuario = await api.patch('/auth/profile/', {
        news_subscribed: next,
      })
      setSubscribed(Boolean(updated.news_subscribed))
      setNotice(
        next
          ? 'Suscripción activada. Recibirás avisos de nuevas promociones.'
          : 'Suscripción cancelada correctamente.'
      )
    } catch (err) {
      setSubscriptionError(
        err instanceof ApiError ? err.message : 'No se pudo actualizar tu suscripción.'
      )
    } finally {
      setSubBusy(false)
    }
  }

  return (
    <main className="commercial-wrap">
      <div
        className="page-head"
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'flex-start',
          gap: '1rem',
          flexWrap: 'wrap',
        }}
      >
        <div>
          <h1>
            <Newspaper size={26} aria-hidden="true" style={{ verticalAlign: 'middle' }} /> Noticias y
            promociones vigentes
          </h1>
          <p>
            Entérate de los nuevos vuelos programados y los descuentos temporales disponibles en
            Alas.
          </p>
        </div>

        {session.authenticated && session.role !== 'ROOT' ? (
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', flexWrap: 'wrap' }}>
            <button
              type="button"
              className={`btn ${subscribed ? 'btn--secondary' : 'btn--primary'} btn--small`}
              disabled={subBusy || subscribed === null}
              onClick={toggleSubscription}
            >
              <Bell size={15} aria-hidden="true" />{' '}
              {subscribed ? 'Cancelar suscripción' : 'Suscribirme a noticias'}
            </button>
          </div>
        ) : !session.authenticated ? (
          <Link to="/login?next=/noticias" className="btn btn--secondary btn--small">
            <Bell size={15} aria-hidden="true" /> Inicia sesión para suscribirte
          </Link>
        ) : null}
      </div>

      {notice && (
        <div className="alert alert--success" role="status" style={{ marginBottom: '1rem' }}>
          <span className="alert__body">{notice}</span>
        </div>
      )}

      {subscriptionError && (
        <div className="alert alert--error" role="alert" style={{ marginBottom: '1rem' }}>
          <span className="alert__body">{subscriptionError}</span>
        </div>
      )}

      {error && (
        <div className="alert alert--error" role="alert" style={{ marginBottom: '1rem' }}>
          <span className="alert__body">{error}</span>
        </div>
      )}

      <div
        style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '1.5rem' }}
        role="tablist"
        aria-label="Filtrar noticias"
      >
        {(
          [
            ['TODAS', 'Todas'],
            ['PROMOCIONES', 'Promociones activas'],
            ['VUELOS', 'Nuevos vuelos programados'],
          ] as const
        ).map(([code, label]) => (
          <button
            key={code}
            type="button"
            role="tab"
            aria-selected={categoria === code}
            className={`btn ${categoria === code ? 'btn--primary' : 'btn--secondary'} btn--small`}
            onClick={() => setCategoria(code)}
          >
            {label}
          </button>
        ))}
      </div>

      {loading ? (
        <p role="status">Cargando noticias y promociones…</p>
      ) : error ? null : items.length === 0 ? (
        <div className="empty-state">
          <strong>Actualmente no existen noticias ni promociones vigentes disponibles.</strong>
          <p>
            Las publicaciones de vuelos realizados o cancelados se retiran automáticamente. Vuelve
            pronto o consulta directamente nuestro buscador de vuelos.
          </p>
          <Link to="/vuelos" className="btn btn--primary">
            Ir al buscador de vuelos
          </Link>
        </div>
      ) : (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(310px, 1fr))',
            gap: '1.25rem',
          }}
        >
          {items.map((item) => {
            const v = item.vuelo_detalle
            const displayPrice = item.es_promocion && item.promocion_precio
              ? Number(item.promocion_precio)
              : Number(v.precio_vigente_economica)
            const formattedPrice = new Intl.NumberFormat('es-CO', {
              style: 'currency',
              currency: 'COP',
              maximumFractionDigits: 0,
            }).format(displayPrice)
            const priceLabel = item.es_promocion
              ? `Precio promocional por persona · ${item.promocion_clase === 'PRIMERA_CLASE' ? 'Primera clase' : 'Económica'}`
              : 'Desde por persona'

            return (
              <article
                key={item.id}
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
                  <div style={{ position: 'relative', height: 155, background: '#1e1b4b' }}>
                    <img
                      src={item.imagen_url || '/destinations/generic.svg'}
                      alt={`Vuelo ${v.origen} hacia ${v.destino}`}
                      style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
                    />
                    <span
                      className={`tag tag--${item.es_promocion ? 'warning' : 'success'}`}
                      style={{ position: 'absolute', top: '0.75rem', left: '0.75rem' }}
                    >
                      {item.es_promocion ? (
                        <>
                          <Tag size={13} aria-hidden="true" /> Promoción vigente
                        </>
                      ) : (
                        <>
                          <Sparkles size={13} aria-hidden="true" /> Nuevo vuelo
                        </>
                      )}
                    </span>
                  </div>

                  <div style={{ padding: '1.15rem' }}>
                    <div style={{ fontSize: '0.8rem', color: '#64748b', marginBottom: '0.25rem' }}>
                      Código {v.codigo_vuelo} · {v.tipo_vuelo === 'INTERNACIONAL' ? 'Internacional' : 'Nacional'}
                    </div>
                    <h2 style={{ fontSize: '1.15rem', margin: '0 0 0.4rem' }}>
                      {v.origen} → {v.destino}
                    </h2>
                    <p style={{ fontSize: '0.88rem', color: '#475569', margin: '0 0 0.75rem' }}>
                      <Calendar size={14} aria-hidden="true" style={{ verticalAlign: 'middle' }} />{' '}
                      Salida: {v.fecha_salida} a las {v.hora_salida.slice(0, 5)} · Llegada:{' '}
                      {v.hora_llegada.slice(0, 5)}
                    </p>
                    <p style={{ fontSize: '0.86rem', color: '#334155', margin: '0 0 0.75rem' }}>
                      {item.contenido}
                    </p>
                    {item.es_promocion && item.promocion_vigente_hasta && (
                      <div style={{ fontSize: '0.8rem', color: '#b45309', fontWeight: 600 }}>
                        Oferta en{' '}
                        {item.promocion_clase === 'PRIMERA_CLASE' ? 'Primera Clase' : 'Económica'}{' '}
                        hasta {new Date(item.promocion_vigente_hasta).toLocaleString('es-CO')}
                      </div>
                    )}
                  </div>
                </div>

                <div
                  style={{
                    padding: '0.9rem 1.15rem',
                    borderTop: '1px solid #e2e8f0',
                    background: '#f8fafc',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    gap: '0.75rem',
                  }}
                >
                  <div>
                    <span style={{ fontSize: '0.75rem', color: '#64748b', display: 'block' }}>
                      {priceLabel}
                    </span>
                    <strong style={{ fontSize: '1.1rem', color: 'var(--color-primary)' }}>
                      {formattedPrice} COP
                    </strong>
                  </div>

                  {session.authenticated &&
                  session.role === 'CLIENTE' &&
                  session.is_email_verified ? (
                    <button
                      type="button"
                      className="btn btn--primary btn--small"
                      onClick={() =>
                        setBookingTarget({
                          vuelo: v,
                          clase: item.promocion_clase || 'ECONOMICA',
                        })
                      }
                    >
                      Reservar o comprar
                    </button>
                  ) : (
                    <Link
                      to={`/vuelos?origen_id=${v.origen_id ?? ''}&destino_id=${v.destino_id ?? ''}&fecha_salida=${v.fecha_salida}&pasajeros=1`}
                      className="btn btn--primary btn--small"
                    >
                      Ver vuelo
                    </Link>
                  )}
                </div>
              </article>
            )
          })}
        </div>
      )}

      {bookingTarget && (
        <BookingModal
          vuelo={bookingTarget.vuelo}
          session={session}
          initialClase={bookingTarget.clase}
          initialPasajeros={1}
          onClose={() => setBookingTarget(null)}
          onSuccess={(mensaje) => {
            setBookingTarget(null)
            setNotice(mensaje)
            loadNews()
          }}
        />
      )}
    </main>
  )
}
