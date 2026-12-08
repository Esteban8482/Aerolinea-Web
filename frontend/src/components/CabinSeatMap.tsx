import { useState, type CSSProperties } from 'react'
import { Armchair, Check, LockKeyhole, Users } from 'lucide-react'
import { Dialog } from './UI'
import { cabinSeats } from './cabinLayout'
import type { Silla, Vuelo } from '../types/flight'
import './cabin-seat-map.css'

interface CabinSeatMapProps {
  seats: Silla[]
  flightType: Vuelo['tipo_vuelo']
  ticketClass: Silla['clase']
  currentSeatId?: number | null
  groupSeatIds?: number[]
  reservedHoldCount?: number
  disabled?: boolean
  busy?: boolean
  onConfirmSeat: (seat: Silla) => Promise<void> | void
}

export default function CabinSeatMap({
  seats,
  flightType,
  ticketClass,
  currentSeatId = null,
  groupSeatIds = [],
  reservedHoldCount = 0,
  disabled = false,
  busy = false,
  onConfirmSeat,
}: CabinSeatMapProps) {
  const [candidate, setCandidate] = useState<Silla | null>(null)
  const cabin = cabinSeats(seats, flightType)
  if (!cabin)
    return (
      <p role="alert" className="alert alert--error">
        No se pudo verificar la distribución de sillas. Actualiza el mapa antes
        de seleccionar.
      </p>
    )
  const { layout, positions } = cabin
  const currentSeat = seats.find((s) => s.id === currentSeatId)
  const eligible = (seat: Silla) =>
    seat.clase === ticketClass &&
    seat.estado === 'DISPONIBLE' &&
    seat.id !== currentSeatId &&
    !groupSeatIds.includes(seat.id)
  const liveCandidate = candidate ? positions.get(candidate.codigo_silla) : null
  const selected =
    liveCandidate &&
    liveCandidate.id === candidate?.id &&
    eligible(liveCandidate)
      ? liveCandidate
      : null

  function renderSeat(seat: Silla | undefined, code: string) {
    if (!seat)
      return (
        <span key={code} className="aircraft-seat-empty" aria-hidden="true" />
      )
    const current = seat.id === currentSeatId
    const group = !current && groupSeatIds.includes(seat.id)
    const otherClass = seat.clase !== ticketClass
    const state = current
      ? 'current'
      : group
        ? 'group'
        : otherClass
          ? 'other'
          : seat.estado === 'RESERVADA'
            ? 'reserved'
            : seat.estado === 'OCUPADA'
              ? 'occupied'
              : 'available'
    const status = {
      current: 'Tu silla actual',
      group: 'Silla de tu grupo',
      other: 'Otra clase, no disponible para tu tarifa',
      reserved: 'Reservada',
      occupied: 'Ocupada',
      available: 'Disponible para seleccionar',
    }[state]
    const label = `Silla ${seat.codigo_silla}, ${status}${seat.espacio_extra ? ', espacio extra' : ''}`
    return (
      <button
        key={code}
        type="button"
        className={`aircraft-seat aircraft-seat--${state}${selected?.id === seat.id ? ' aircraft-seat--candidate' : ''}`}
        data-seat-code={seat.codigo_silla}
        data-seat-id={seat.id}
        data-state={state}
        disabled={!eligible(seat) || disabled || busy}
        onClick={() => setCandidate(seat)}
        title={label}
        aria-label={label}
      >
        {current ? (
          <Check aria-hidden="true" />
        ) : group ? (
          <Users aria-hidden="true" />
        ) : state === 'occupied' || state === 'reserved' ? (
          <LockKeyhole aria-hidden="true" />
        ) : (
          <Armchair aria-hidden="true" />
        )}
        <strong>{seat.codigo_silla}</strong>
        {seat.espacio_extra && (
          <span className="aircraft-seat-extra" aria-hidden="true">
            +
          </span>
        )}
      </button>
    )
  }

  return (
    <div
      className="cabin-seat-map"
      aria-label="Mapa gráfico interactivo de sillas del avión"
    >
      <div className="aircraft-map-heading">
        <div>
          <strong>{layout.title}</strong>
          <p>
            {seats.length} sillas ·{' '}
            {layout.aisles === 1 ? 'Un pasillo central' : 'Dos pasillos'}
          </p>
        </div>
        <span>Frente del avión ↑</span>
      </div>
      <div className="aircraft-legend" aria-label="Estados de las sillas">
        {[
          ['available', 'Disponible'],
          ['occupied', 'Ocupada'],
          ['reserved', 'Reservada'],
          ['current', 'Tu silla'],
          ['group', 'Tu grupo'],
          ['other', 'Otra clase'],
          ['candidate', 'Selección'],
        ].map(([state, label]) => (
          <span key={state}>
            <i
              className={`aircraft-key aircraft-seat--${state}`}
              aria-hidden="true"
            />
            {label}
          </span>
        ))}
        <span>
          <b aria-hidden="true">+</b> Espacio extra
        </span>
      </div>
      {reservedHoldCount > 0 && (
        <p className="aircraft-holds">
          Cupos retenidos en reservas sin silla numerada: {reservedHoldCount}
        </p>
      )}
      <p className="aircraft-scroll-hint">
        Desplaza el mapa para recorrer la cabina. En pantallas pequeñas también
        puedes moverlo hacia los lados.
      </p>
      <div
        className="aircraft-viewport"
        tabIndex={0}
        role="region"
        aria-label={`${layout.title}: desplázate para ver todas las filas`}
      >
        <div
          className={`aircraft-stage aircraft-stage--${flightType.toLowerCase()}`}
        >
          <div
            className="aircraft-wing aircraft-wing--left"
            aria-hidden="true"
          />
          <div
            className="aircraft-wing aircraft-wing--right"
            aria-hidden="true"
          />
          <div className="aircraft-fuselage">
            <div className="aircraft-nose" aria-hidden="true">
              <div className="aircraft-cockpit">
                <span />
                <span />
              </div>
              <span>Alas</span>
            </div>
            {layout.sections.map((section) => {
              const columns = [
                '24px',
                ...section.groups.flatMap((letters, index) => [
                  ...(index ? ['24px'] : []),
                  `repeat(${letters.length}, var(--seat-width))`,
                ]),
              ].join(' ')
              const style = { gridTemplateColumns: columns } as CSSProperties
              const letters = section.groups.join('')
              return (
                <section
                  key={section.cabin}
                  className={`aircraft-section ${section.cabin === 'PRIMERA_CLASE' ? 'aircraft-section--first' : ''}`}
                  aria-label={section.title}
                >
                  <div className="aircraft-section-title">
                    <strong>{section.title}</strong>
                    <span>
                      {section.groups.map((g) => g.length).join('-')} ·{' '}
                      {section.count} sillas
                      {section.cabin === ticketClass ? ' · Tu clase' : ''}
                    </span>
                  </div>
                  <div
                    className="aircraft-row aircraft-columns"
                    style={style}
                    aria-hidden="true"
                  >
                    <span>Fila</span>
                    {section.groups.flatMap((group, block) => [
                      ...(block
                        ? [
                            <span
                              key={`aisle-${block}`}
                              className="aircraft-aisle"
                            >
                              ↕
                            </span>,
                          ]
                        : []),
                      ...[...group].map((letter) => (
                        <span key={letter}>{letter}</span>
                      )),
                    ])}
                  </div>
                  {Array.from(
                    { length: section.lastRow - section.firstRow + 1 },
                    (_, i) => section.firstRow + i,
                  ).map((row) => (
                    <div
                      key={row}
                      className="aircraft-row"
                      data-row={row}
                      style={style}
                    >
                      <span
                        className="aircraft-row-number"
                        aria-label={`Fila ${row}`}
                      >
                        {row}
                      </span>
                      {section.groups.flatMap((group, block) => [
                        ...(block
                          ? [
                              <span
                                key={`aisle-${block}`}
                                className="aircraft-aisle"
                                aria-hidden="true"
                              />,
                            ]
                          : []),
                        ...[...group].map((letter) =>
                          renderSeat(
                            positions.get(`${row}${letter}`),
                            `${row}${letter}`,
                          ),
                        ),
                      ])}
                    </div>
                  ))}
                  <span className="sr-only">
                    Columnas de sillas: {letters.split('').join(', ')}.
                  </span>
                </section>
              )
            })}
            <div className="aircraft-tail" aria-hidden="true">
              Parte posterior
            </div>
          </div>
        </div>
      </div>
      {selected && (
        <Dialog
          title="Confirmar cambio de silla"
          onClose={() => setCandidate(null)}
          closeDisabled={busy}
        >
          <p>
            Solo se permite <strong>un único cambio voluntario</strong> de silla
            por tiquete, antes del check-in.
          </p>
          <div className="movement-summary">
            <span>Silla actual</span>
            <strong>{currentSeat?.codigo_silla || 'Asignada en compra'}</strong>
          </div>
          <div className="movement-summary">
            <span>Nueva silla seleccionada</span>
            <strong>
              {selected.codigo_silla}
              {selected.espacio_extra ? ' · Espacio extra' : ''}
            </strong>
          </div>
          <div className="form-actions">
            <button
              type="button"
              className="btn btn--primary"
              disabled={busy || disabled}
              onClick={async () => {
                if (!eligible(selected)) return
                await onConfirmSeat(selected)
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
