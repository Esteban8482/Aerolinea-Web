import { useEffect, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowRight, Compass, Newspaper, Plane, Search, Sparkles, Tag } from 'lucide-react'
import { api, ApiError } from '../api'
import FlightCitySelect from '../components/FlightCitySelect'
import type { Choice } from '../components/RemoteSelect'
import type { Vuelo } from '../types/flight'

interface HomeNewsItem {
  id: number
  titulo: string
  imagen_url: string
  es_promocion: boolean
  promocion_precio: string | null
  vuelo_detalle: Vuelo
}

interface HomeRecommendation extends Vuelo {
  motivo: string
}

interface HomePageProps {
  session?: {
    authenticated: boolean
    role: string | null
    is_email_verified: boolean
  }
}

export default function HomePage({ session }: HomePageProps) {
  const [tipoTrayecto, setTipoTrayecto] = useState<'UNICO' | 'COMPLETO'>('UNICO')
  const [origenId, setOrigenId] = useState<number>(0)
  const [destinoId, setDestinoId] = useState<number>(0)
  const [fechaSalida, setFechaSalida] = useState('')
  const [fechaRegreso, setFechaRegreso] = useState('')
  const [pasajeros, setPasajeros] = useState<number>(1)
  const [clase, setClase] = useState<'' | 'ECONOMICA' | 'PRIMERA_CLASE'>('')

  const [searchError, setSearchError] = useState('')
  const [destinations, setDestinations] = useState<(Choice & { imagen_url?: string })[]>([])
  const [destinationError, setDestinationError] = useState(false)
  const [featuredNews, setFeaturedNews] = useState<HomeNewsItem[]>([])
  const [featuredNewsError, setFeaturedNewsError] = useState('')
  const [recommendations, setRecommendations] = useState<HomeRecommendation[]>([])
  const [recommendationsError, setRecommendationsError] = useState('')

  const navigate = useNavigate()

  useEffect(() => {
    api
      .get('/flights/city-options/?side=destination&passengers=1')
      .then((data) => setDestinations((data.results || []).slice(0, 3)))
      .catch(() => setDestinationError(true))

    api
      .get('/sales/flight-news/')
      .then((data) => {
        setFeaturedNews((data.results || []).slice(0, 4))
        setFeaturedNewsError('')
      })
      .catch((error) => {
        setFeaturedNewsError(
          error instanceof ApiError
            ? error.message
            : 'No fue posible cargar las noticias y promociones destacadas.'
        )
      })
  }, [])

  useEffect(() => {
    if (session?.authenticated && session.role === 'CLIENTE') {
      setRecommendationsError('')
      api
        .get('/flights/recommendations/')
        .then((data: HomeRecommendation[]) => {
          setRecommendations((data || []).slice(0, 3))
          setRecommendationsError('')
        })
        .catch((error) => {
          setRecommendationsError(
            error instanceof ApiError
              ? error.message
              : 'No fue posible cargar tus recomendaciones.'
          )
        })
    } else {
      setRecommendations([])
      setRecommendationsError('')
    }
  }, [session?.authenticated, session?.role])

  function handleSearch(e: FormEvent) {
    e.preventDefault()
    setSearchError('')
    if (origenId && destinoId && origenId === destinoId) {
      setSearchError('El origen y el destino no pueden ser la misma ciudad.')
      return
    }
    if (tipoTrayecto === 'COMPLETO') {
      if (!fechaSalida || !fechaRegreso) {
        setSearchError('Para ida y regreso debes seleccionar ambas fechas.')
        return
      }
      if (fechaRegreso < fechaSalida) {
        setSearchError('La fecha de regreso no puede ser anterior a la de salida.')
        return
      }
    }

    const payload: Record<string, string> = {
      tipo_trayecto: tipoTrayecto,
      pasajeros: String(pasajeros),
    }
    if (clase) payload.clase = clase
    if (origenId) payload.origen_id = String(origenId)
    if (destinoId) payload.destino_id = String(destinoId)
    if (fechaSalida) payload.fecha_salida = fechaSalida
    if (tipoTrayecto === 'COMPLETO' && fechaRegreso) payload.fecha_regreso = fechaRegreso

    const params = new URLSearchParams(payload)
    navigate(`/vuelos?${params.toString()}`)
  }

  return (
    <main className="home-page">
      <section className="alas-home-hero">
        <div>
          <span>Tu próxima aventura</span>
          <h1>El mundo está a un vuelo de distancia.</h1>
          <p>Encuentra destinos nacionales e internacionales y organiza tu viaje con Alas.</p>
        </div>
        <Plane aria-hidden="true" size={108} />
      </section>

      <section className="alas-home-search" aria-label="Buscar vuelos">
        <div className="flight-search-box home-search-box">
          <form onSubmit={handleSearch} className="home-search-form">
            <div className="home-trip-options" role="radiogroup" aria-label="Tipo de trayecto">
              <label className="home-trip-option">
                <input
                  type="radio"
                  name="trayecto"
                  checked={tipoTrayecto === 'UNICO'}
                  onChange={() => setTipoTrayecto('UNICO')}
                />
                Solo ida
              </label>
              <label className="home-trip-option">
                <input
                  type="radio"
                  name="trayecto"
                  checked={tipoTrayecto === 'COMPLETO'}
                  onChange={() => setTipoTrayecto('COMPLETO')}
                />
                Ida y regreso
              </label>
            </div>

            <div className="flight-search-grid">
              <FlightCitySelect
                side="origin"
                value={origenId}
                opposite={destinoId}
                date={fechaSalida}
                passengers={pasajeros}
                travelClass={clase}
                onChange={(id) => setOrigenId(id || 0)}
              />
              <FlightCitySelect
                side="destination"
                value={destinoId}
                opposite={origenId}
                date={fechaSalida}
                passengers={pasajeros}
                travelClass={clase}
                onChange={(id) => setDestinoId(id || 0)}
              />

              <div className="form-group">
                <label className="form-label" htmlFor="home-departure-date">
                  Fecha de salida
                </label>
                <input
                  id="home-departure-date"
                  type="date"
                  className="form-input"
                  value={fechaSalida}
                  onChange={(e) => setFechaSalida(e.target.value)}
                />
              </div>

              {tipoTrayecto === 'COMPLETO' && (
                <div className="form-group">
                  <label className="form-label" htmlFor="home-return-date">
                    Fecha de regreso
                  </label>
                  <input
                    id="home-return-date"
                    type="date"
                    className="form-input"
                    value={fechaRegreso}
                    onChange={(e) => setFechaRegreso(e.target.value)}
                  />
                </div>
              )}

              <div className="form-group">
                <label className="form-label" htmlFor="home-passengers">
                  Pasajeros
                </label>
                <select
                  id="home-passengers"
                  className="form-select"
                  value={pasajeros}
                  onChange={(e) => setPasajeros(Number(e.target.value))}
                >
                  {[1, 2, 3, 4, 5].map((n) => (
                    <option key={n} value={n}>
                      {n} {n === 1 ? 'viajero' : 'viajeros'}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label className="form-label" htmlFor="home-class">
                  Clase de viaje
                </label>
                <select
                  id="home-class"
                  className="form-select"
                  value={clase}
                  onChange={(event) =>
                    setClase(event.target.value as '' | 'ECONOMICA' | 'PRIMERA_CLASE')
                  }
                >
                  <option value="">Cualquier clase disponible</option>
                  <option value="ECONOMICA">Económica</option>
                  <option value="PRIMERA_CLASE">Primera clase</option>
                </select>
              </div>
            </div>

            {searchError && (
              <div className="form-error" role="alert">
                {searchError}
              </div>
            )}

            <button type="submit" className="btn btn--primary home-search-submit">
              <Search aria-hidden="true" size={18} /> Buscar vuelos disponibles
            </button>
            <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', marginTop: '0.35rem' }}>
              <Link to="/vuelos">Ver catálogo por ciudad</Link>
              <Link to="/noticias">Ver noticias y promociones</Link>
            </div>
          </form>
        </div>
      </section>

      {featuredNewsError && (
        <div className="alert alert--error" role="alert" style={{ margin: '1rem 0' }}>
          <span className="alert__body">{featuredNewsError}</span>
        </div>
      )}

      {/* Vuelos programados y promociones con imagen alusiva (RF-ADM-15 / HU-018) */}
      {featuredNews.length > 0 && (
        <section className="alas-destinations" aria-label="Vuelos recientes y promociones">
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: '1rem',
              flexWrap: 'wrap',
              marginBottom: '1rem',
            }}
          >
            <h2 style={{ margin: 0 }}>
              <Newspaper size={22} aria-hidden="true" style={{ verticalAlign: 'middle' }} /> Vuelos
              destacados y noticias
            </h2>
            <Link to="/noticias" className="btn btn--secondary btn--small">
              Ver todas las noticias <ArrowRight size={15} aria-hidden="true" />
            </Link>
          </div>
          <div>
            {featuredNews.map((item) => {
              const v = item.vuelo_detalle
              const price = item.es_promocion && item.promocion_precio
                ? Number(item.promocion_precio)
                : Number(v.precio_vigente_economica)
              return (
                <article key={item.id} style={{ padding: 0, overflow: 'hidden' }}>
                  <div style={{ position: 'relative', height: 140 }}>
                    <img
                      src={item.imagen_url || '/destinations/generic.svg'}
                      alt={`Vuelo ${v.origen} a ${v.destino}`}
                      style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
                    />
                    <span
                      className={`tag tag--${item.es_promocion ? 'warning' : 'success'}`}
                      style={{ position: 'absolute', top: '0.6rem', left: '0.6rem' }}
                    >
                      {item.es_promocion ? (
                        <>
                          <Tag size={12} aria-hidden="true" /> Promoción
                        </>
                      ) : (
                        <>
                          <Sparkles size={12} aria-hidden="true" /> {v.codigo_vuelo}
                        </>
                      )}
                    </span>
                  </div>
                  <div style={{ padding: '1rem' }}>
                    <h3 style={{ margin: '0 0 0.35rem' }}>
                      {v.origen} → {v.destino}
                    </h3>
                    <p style={{ margin: '0 0 0.65rem', fontSize: '0.86rem', color: '#475569' }}>
                      {v.fecha_salida} · {v.hora_salida.slice(0, 5)} · Desde{' '}
                      <strong>
                        {new Intl.NumberFormat('es-CO', {
                          style: 'currency',
                          currency: 'COP',
                          maximumFractionDigits: 0,
                        }).format(price)}
                      </strong>
                    </p>
                    <Link
                      to={`/vuelos?origen_id=${v.origen_id ?? ''}&destino_id=${v.destino_id ?? ''}&fecha_salida=${v.fecha_salida}&pasajeros=1`}
                    >
                      Consultar vuelo <ArrowRight size={16} aria-hidden="true" />
                    </Link>
                  </div>
                </article>
              )
            })}
          </div>
        </section>
      )}

      {recommendationsError && (
        <div className="alert alert--error" role="alert" style={{ margin: '1rem 0' }}>
          <span className="alert__body">{recommendationsError}</span>
        </div>
      )}

      {/* Recomendaciones personalizadas exclusivas para rol CLIENTE (HU-020) */}
      {session?.authenticated && session.role === 'CLIENTE' && recommendations.length > 0 && (
        <section className="alas-destinations" aria-label="Recomendaciones para usted">
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: '1rem',
              flexWrap: 'wrap',
              marginBottom: '1rem',
            }}
          >
            <h2 style={{ margin: 0 }}>
              <Compass size={22} aria-hidden="true" style={{ verticalAlign: 'middle' }} />{' '}
              Recomendaciones para usted
            </h2>
            <Link to="/recomendaciones" className="btn btn--secondary btn--small">
              Ver panel completo <ArrowRight size={15} aria-hidden="true" />
            </Link>
          </div>
          <div>
            {recommendations.map((v) => (
              <article key={v.id} style={{ padding: 0, overflow: 'hidden' }}>
                <img
                  src={v.imagen_url || '/destinations/generic.svg'}
                  alt={`${v.origen} hacia ${v.destino}`}
                  style={{ width: '100%', height: 135, objectFit: 'cover', display: 'block' }}
                />
                <div style={{ padding: '1rem' }}>
                  <span style={{ fontSize: '0.76rem', color: 'var(--color-primary)', fontWeight: 600 }}>
                    {v.motivo}
                  </span>
                  <h3 style={{ margin: '0.2rem 0 0.35rem' }}>
                    {v.origen} → {v.destino}
                  </h3>
                  <p style={{ margin: '0 0 0.65rem', fontSize: '0.86rem', color: '#475569' }}>
                    {v.fecha_salida} · {v.hora_salida.slice(0, 5)}
                  </p>
                  <Link to="/recomendaciones">
                    Ver recomendación <ArrowRight size={16} aria-hidden="true" />
                  </Link>
                </div>
              </article>
            ))}
          </div>
        </section>
      )}

      <section className="alas-destinations">
        <h2>Explora nuestros destinos</h2>
        {destinationError && <p role="alert">No se pudieron cargar los destinos.</p>}
        <div>
          {destinations.map((city) => (
            <article key={city.id} style={{ padding: 0, overflow: 'hidden' }}>
              <img
                src={city.imagen_url || '/destinations/generic.svg'}
                alt={city.nombre || city.name || city.label}
                style={{ width: '100%', height: 135, objectFit: 'cover', display: 'block' }}
              />
              <div style={{ padding: '1rem' }}>
                <h3 style={{ marginTop: 0 }}>{city.nombre || city.name || city.label}</h3>
                <Link to={`/vuelos?destino_id=${city.id}&pasajeros=1`}>
                  Explorar vuelos <ArrowRight size={16} aria-hidden="true" />
                </Link>
              </div>
            </article>
          ))}
        </div>
      </section>
    </main>
  )
}
