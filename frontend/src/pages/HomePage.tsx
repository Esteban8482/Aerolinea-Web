import { useEffect, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ArrowRight, Search, Plane } from 'lucide-react'
import { api, ApiError } from '../api'
import FlightCitySelect from '../components/FlightCitySelect'
import type { Choice } from '../components/RemoteSelect'

export default function HomePage() {
  const [tipoTrayecto, setTipoTrayecto] = useState<'UNICO' | 'COMPLETO'>('UNICO')
  const [origenId, setOrigenId] = useState<number>(0)
  const [destinoId, setDestinoId] = useState<number>(0)
  const [fechaSalida, setFechaSalida] = useState('')
  const [fechaRegreso, setFechaRegreso] = useState('')
  const [pasajeros, setPasajeros] = useState<number>(1)
  const [clase, setClase] = useState<'' | 'ECONOMICA' | 'PRIMERA_CLASE'>('')

  const [loading, setLoading] = useState(false)
  const [searchError, setSearchError] = useState('')
  const [destinations, setDestinations] = useState<Choice[]>([])
  const [destinationError, setDestinationError] = useState(false)
  const navigate = useNavigate()
  useEffect(() => {
    api.get('/flights/city-options/?side=destination&passengers=1')
      .then(data => setDestinations(data.results.slice(0, 3)))
      .catch(() => setDestinationError(true))
  }, [])
  async function handleSearch(e: FormEvent) {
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
    setLoading(true)


    try {
      const payload: Record<string, unknown> = {
        tipo_trayecto: tipoTrayecto,
        pasajeros,
      }
        if (clase) payload.clase = clase
      if (origenId) payload.origen_id = origenId
      if (destinoId) payload.destino_id = destinoId
      if (fechaSalida) payload.fecha_salida = fechaSalida
      if (tipoTrayecto === 'COMPLETO' && fechaRegreso) payload.fecha_regreso = fechaRegreso

      await api.post('/flights/search/', payload)
      const params = new URLSearchParams(Object.entries(payload).map(([key,value]) => [key,String(value)]))
      navigate(`/vuelos?${params}`)
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : 'Error al buscar vuelos.'
      setSearchError(msg)

    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="home-page">
      <section className="alas-home-hero">
        <div><span>Tu próxima aventura</span><h1>El mundo está a un vuelo de distancia.</h1>
        <p>Encuentra destinos nacionales e internacionales y organiza tu viaje con Alas.</p></div>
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
              <FlightCitySelect side="origin" value={origenId} opposite={destinoId} date={fechaSalida} passengers={pasajeros} travelClass={clase} onChange={id => setOrigenId(id || 0)} />
              <FlightCitySelect side="destination" value={destinoId} opposite={origenId} date={fechaSalida} passengers={pasajeros} travelClass={clase} onChange={id => setDestinoId(id || 0)} />

              <div className="form-group">
                <label className="form-label" htmlFor="home-departure-date">Fecha de salida</label>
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
                  <label className="form-label" htmlFor="home-return-date">Fecha de regreso</label>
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
                <label className="form-label" htmlFor="home-passengers">Pasajeros</label>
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
                <label className="form-label" htmlFor="home-class">Clase de viaje</label>
                <select id="home-class" className="form-select" value={clase} onChange={(event) => setClase(event.target.value as '' | 'ECONOMICA' | 'PRIMERA_CLASE')}>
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

            <button
              type="submit"
              disabled={loading}
              className="btn btn--primary home-search-submit"
              aria-busy={loading}
            >
              {loading ? 'Buscando vuelos...' : <><Search aria-hidden="true" size={18} /> Buscar vuelos disponibles</>}
            </button>
          <Link to="/vuelos">Ver catálogo por ciudad</Link>
          </form>
        </div>
      </section>

      <section className="alas-destinations"><h2>Explora nuestros destinos</h2>
        {destinationError && <p role="alert">No se pudieron cargar los destinos.</p>}
        <div>{destinations.map(city => <article key={city.id}><h3>{city.nombre || city.name || city.label}</h3>
          <Link to={`/vuelos?destino_id=${city.id}&pasajeros=1`}>Explorar vuelos <ArrowRight size={16} aria-hidden="true" /></Link>
        </article>)}</div>
      </section>
    </main>
  )
}
