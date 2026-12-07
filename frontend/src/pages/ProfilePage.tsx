import ResendVerification from '../components/ResendVerification'
import { ageAt, validPhone, phoneMessage, validPersonalName, validPersonalDocument, normalizeDocument } from '../bookingValidation'
import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  Armchair,
  Bell,
  Download,
  Filter,
  Pencil,
  PlaneTakeoff,
  UserRound,
  Wallet,
} from 'lucide-react'
import { api, ApiError } from '../api'
import CabinSeatMap, { formatSeatCode } from '../components/CabinSeatMap'
import CatalogueSelect from '../components/CatalogueSelect'
import LocationFields from '../components/LocationFields'
import WalletPanel from '../components/WalletPanel'
import { Dialog } from '../components/UI'
import { OperationPendingError, useConfirmedPurchase } from '../operations'
import type { HistoryOperation, PerfilUsuario, Silla, Tiquete } from '../types/flight'

interface ProfilePageProps {
  section?: 'profile' | 'trips' | 'wallet'
  onPasswordChanged: () => void
  session: {
    authenticated: boolean
    role: string | null
    is_email_verified: boolean
  }
}

export default function ProfilePage({
  session,
  onPasswordChanged,
  section = 'profile',
}: ProfilePageProps) {
  const navigate = useNavigate()
  const [profile, setProfile] = useState<PerfilUsuario | null>(null)
  const [avatarUrl, setAvatarUrl] = useState<string | null>(null)
  const [avatarTick, setAvatarTick] = useState(0)

  const [historyItems, setHistoryItems] = useState<HistoryOperation[]>([])
  const [categoria, setCategoria] = useState<'TODAS' | 'COMPRAS' | 'RESERVAS' | 'CANCELACIONES'>('TODAS')
  const [estadoFiltro, setEstadoFiltro] = useState('')
  const [fechaDesde, setFechaDesde] = useState('')
  const [fechaHasta, setFechaHasta] = useState('')
  const [vueloFiltro, setVueloFiltro] = useState('')

  const [loading, setLoading] = useState(true)
  const [notification, setNotification] = useState<{ type: 'success' | 'error'; message: string } | null>(
    null
  )

  // Edición de perfil
  const [editingProfile, setEditingProfile] = useState(false)
  const [changingBirthPlace, setChangingBirthPlace] = useState(false)
  const [savingProfile, setSavingProfile] = useState(false)
  const [profileForm, setProfileForm] = useState({
    username: '',
    first_name: '',
    last_name: '',
    document_type: '',
    document_number: '',
    birth_date: '',
    birth_city_id: '',
    gender: '',
    phone: '',
    news_subscribed: false,
  })
  const [profileImageFile, setProfileImageFile] = useState<File | null>(null)

  const purchase = useConfirmedPurchase()
  const [purchaseApproval, setPurchaseApproval] = useState<{
    total: string
    balance: string
    resolve: (accepted: boolean) => void
  } | null>(null)
  const approvalResolver = useRef<((accepted: boolean) => void) | null>(null)
  useEffect(() => () => { approvalResolver.current?.(false) }, [session.authenticated, session.role])


  const [cancelConfirmation, setCancelConfirmation] = useState<{
    kind: 'COMPRA' | 'RESERVA'
    id: number
    label: string
  } | null>(null)
  const [cancelBusy, setCancelBusy] = useState(false)

  // Estado para cambio de silla con mapa gráfico de cabina
  const [selectedTicket, setSelectedTicket] = useState<{
    ticket: Tiquete
    groupSeatIds: number[]
    reservedHoldCount: number
  } | null>(null)
  const [seatMap, setSeatMap] = useState<Silla[]>([])
  const [loadingSeatMap, setLoadingSeatMap] = useState(false)
  const [changingSeat, setChangingSeat] = useState(false)

  const [rootPassword, setRootPassword] = useState({
    current_password: '',
    password: '',
    password_confirmation: '',
  })
  const [passwordVisibility, setPasswordVisibility] = useState({
    current: false,
    next: false,
    confirmation: false,
  })
  const [passwordError, setPasswordError] = useState('')
  const [passwordBusy, setPasswordBusy] = useState(false)
  const passwordSubmission = useRef(false)

  const syncProfileForm = useCallback((prof: PerfilUsuario) => {
    setProfileForm({
      username: prof.username || '',
      first_name: prof.first_name || '',
      last_name: prof.last_name || '',
      document_type: prof.document_type || 'CC',
      document_number: prof.document_number || '',
      birth_date: prof.birth_date || '',
      birth_city_id: prof.birth_city_id ? String(prof.birth_city_id) : '',
      gender: prof.gender || '',
      phone: prof.phone || '',
      news_subscribed: Boolean(prof.news_subscribed),
    })
    setProfileImageFile(null)
    setChangingBirthPlace(!prof.birth_city_id && prof.role === 'ADMINISTRADOR')
  }, [])

  const historyGeneration = useRef(0)
  const loadHistory = useCallback(async () => {
    const generation = ++historyGeneration.current
    if (!(section === 'trips' && session.role === 'CLIENTE' && session.is_email_verified)) {
      setHistoryItems([])
      return
    }
    const params = new URLSearchParams()
    params.set('categoria', categoria)
    if (estadoFiltro) params.set('estado', estadoFiltro)
    if (fechaDesde) params.set('fecha_desde', fechaDesde)
    if (fechaHasta) params.set('fecha_hasta', fechaHasta)
    if (vueloFiltro.trim()) params.set('vuelo', vueloFiltro.trim())
    const items = await api.get(`/sales/history/?${params.toString()}`)
    if (generation !== historyGeneration.current) return
    setHistoryItems(items)
  }, [
    section,
    session.role,
    session.is_email_verified,
    categoria,
    estadoFiltro,
    fechaDesde,
    fechaHasta,
    vueloFiltro,
  ])

  useEffect(() => {
    let active = true
    void loadHistory().catch(error => {
      if (!active) return
      setNotification({ type: 'error', message: error instanceof ApiError ? error.message : 'No fue posible consultar el historial.' })
    })
    return () => { active = false; ++historyGeneration.current }
  }, [loadHistory])

  const loadData = useCallback(async () => {
    if (!session.authenticated) return
    setLoading(true)
    try {
      const profData: PerfilUsuario = await api.get('/auth/profile/')
      setProfile(profData)
      syncProfileForm(profData)
    } catch (error) {
      const message =
        error instanceof ApiError
          ? error.message
          : 'No fue posible cargar la información de tu cuenta.'
      setNotification({ type: 'error', message })
    } finally {
      setLoading(false)
    }
  }, [session.authenticated, syncProfileForm])

  useEffect(() => {
    loadData()
  }, [loadData])

  useEffect(() => {
    let active = true
    let objectUrl: string | null = null
    if (section === 'profile' && profile?.has_profile_image) {
      api
        .getBlobWithHeaders('/auth/profile/avatar/')
        .then((blob) => {
          if (!active) return
          objectUrl = URL.createObjectURL(blob)
          setAvatarUrl(objectUrl)
        })
        .catch(() => {
          if (active) setAvatarUrl(null)
        })
    } else {
      setAvatarUrl(null)
    }
    return () => {
      active = false
      if (objectUrl) URL.revokeObjectURL(objectUrl)
    }
  }, [section, profile?.has_profile_image, avatarTick])

  function updateRootPassword(field: keyof typeof rootPassword, value: string) {
    setRootPassword((current) => ({ ...current, [field]: value }))
    setPasswordError('')
  }

  async function handleRootPasswordChange(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (passwordSubmission.current) return
    setPasswordError('')
    if (!rootPassword.current_password) {
      setPasswordError('Ingresa tu contraseña actual.')
      return
    }
    if (rootPassword.password.length < 12) {
      setPasswordError('La nueva contraseña debe tener al menos 12 caracteres.')
      return
    }
    if (rootPassword.password !== rootPassword.password_confirmation) {
      setPasswordError('Las contraseñas nuevas no coinciden.')
      return
    }

    passwordSubmission.current = true
    setPasswordBusy(true)
    try {
      await api.post('/users/root/password/', rootPassword)
      setRootPassword({ current_password: '', password: '', password_confirmation: '' })
      onPasswordChanged()
      navigate('/login', { replace: true })
    } catch (error) {
      if (error instanceof ApiError) {
        if (error.status === 401 && error.code === 'current_password_invalid') {
          setPasswordError('La contraseña actual no es correcta.')
        } else if (error.status === 429) {
          setPasswordError(
            'Se alcanzó el límite temporal de intentos. Espera 15 minutos antes de volver a intentarlo.'
          )
        } else if (error.status === 400) {
          const details = Object.values(error.details).flat().map(String).join(' ')
          setPasswordError(details || error.message)
        } else {
          setPasswordError(error.message)
        }
      } else {
        setPasswordError('No fue posible contactar el servidor. Inténtalo nuevamente.')
      }
    } finally {
      passwordSubmission.current = false
      setPasswordBusy(false)
    }
  }

  async function handleToggleSubscription(nextState: boolean) {
    setSavingProfile(true)
    setNotification(null)
    try {
      const updated: PerfilUsuario = await api.patch('/auth/profile/', {
        news_subscribed: nextState,
      })
      setProfile(updated)
      syncProfileForm(updated)
      setNotification({
        type: 'success',
        message: nextState
          ? 'Te suscribiste al boletín de noticias y promociones de Alas.'
          : 'Cancelaste tu suscripción a noticias y promociones.',
      })
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : 'No se pudo actualizar tu suscripción.'
      setNotification({ type: 'error', message: msg })
    } finally {
      setSavingProfile(false)
    }
  }

  async function handleSaveProfile(e: FormEvent) {
    e.preventDefault()
    setNotification(null)
    if ([profileForm.first_name, profileForm.last_name].some(value => value && !validPersonalName(value))) { setNotification({ type: 'error', message: 'Indica nombres y apellidos válidos con letras y sin caracteres de control.' }); return }
    if (profileForm.document_number && !validPersonalDocument(profileForm.document_number)) { setNotification({ type: 'error', message: 'Indica un documento alfanumérico válido.' }); return }
    if (profileForm.phone && !validPhone(profileForm.phone)) { setNotification({ type: 'error', message: phoneMessage }); return }
    if (profileForm.birth_date && (ageAt(profileForm.birth_date) < 18 || ageAt(profileForm.birth_date) > 120)) { setNotification({ type: 'error', message: 'Indica una edad entre 18 y 120 años.' }); return }
    setSavingProfile(true)
    try {
      const payload: Record<string, string | boolean> = {
        phone: profileForm.phone,
        news_subscribed: profileForm.news_subscribed,
      }
      if (profileForm.username.trim()) payload.username = profileForm.username.trim()
      if (profileForm.first_name.trim()) payload.first_name = profileForm.first_name.trim()
      if (profileForm.last_name.trim()) payload.last_name = profileForm.last_name.trim()
      if (profileForm.document_type) payload.document_type = profileForm.document_type
      if (profileForm.document_number.trim())
        payload.document_number = normalizeDocument(profileForm.document_number)
      if (profileForm.birth_date) payload.birth_date = profileForm.birth_date
      if (profileForm.gender) payload.gender = profileForm.gender
      if (changingBirthPlace && profileForm.birth_city_id) {
        payload.birth_city_id = profileForm.birth_city_id
      }

      let updated: PerfilUsuario
      if (profileImageFile) {
        const form = new FormData()
        for (const [k, v] of Object.entries(payload)) form.append(k, String(v))
        form.append('image', profileImageFile)
        updated = await api.patchMultipart('/auth/profile/', form)
        setAvatarTick((t) => t + 1)
      } else {
        updated = await api.patch('/auth/profile/', payload)
      }
      setProfile(updated)
      syncProfileForm(updated)
      setEditingProfile(false)
      setNotification({ type: 'success', message: 'Tu perfil se actualizó correctamente.' })
    } catch (err) {
      if (err instanceof ApiError) {
        const details = Object.values(err.details).flat().map(String).join(' ')
        setNotification({ type: 'error', message: details || err.message })
      } else {
        setNotification({ type: 'error', message: 'No fue posible guardar los cambios del perfil.' })
      }
    } finally {
      setSavingProfile(false)
    }
  }

  async function executeCancellation() {
    if (!cancelConfirmation) return
    setCancelBusy(true)
    setNotification(null)
    try {
      if (cancelConfirmation.kind === 'COMPRA') {
        await api.post(`/sales/purchases/${cancelConfirmation.id}/cancel/`, {})
        setNotification({
          type: 'success',
          message: 'Compra cancelada exitosamente y valor reembolsado a tu billetera.',
        })
      } else {
        await api.post(`/sales/reservations/${cancelConfirmation.id}/cancel/`, {})
        setNotification({ type: 'success', message: 'Reserva liberada exitosamente.' })
      }
      setCancelConfirmation(null)
      await loadData()
      await loadHistory()
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : 'No se pudo completar la cancelación.'
      setNotification({ type: 'error', message: msg })
    } finally {
      setCancelBusy(false)
    }
  }

  const conversionLock = useRef(false)
  async function handlePayReservation(reservaId: number) {
    if (conversionLock.current) return
    conversionLock.current = true
    setNotification(null)
    try {
      const res = await purchase(
        { reserva_id: reservaId },
        { reserva_id: reservaId },
        (info) =>
          new Promise<boolean>((resolve) => {
            approvalResolver.current = resolve
            setPurchaseApproval({ ...info, resolve })
          })
      )
      if (!res) return
      setNotification({
        type: 'success',
        message: `¡Compra confirmada! Código localizador: ${res.localizador}`,
      })
      await loadData()
      await loadHistory()
    } catch (err) {
      const msg = err instanceof ApiError || err instanceof OperationPendingError ? err.message : 'No se pudo procesar el pago de la reserva.'
      setNotification({ type: 'error', message: msg })
    } finally { conversionLock.current = false }
  }

  async function handleDownloadBoardingPass(ticketId: number) {
    try {
      const blob = await api.getBlobWithHeaders(`/sales/tickets/${ticketId}/boarding-pass/`)
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `boarding-pass-${ticketId}.pdf`
      document.body.appendChild(link)
      link.click()
      link.remove()
      URL.revokeObjectURL(url)
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : 'No se pudo descargar el pasabordo PDF.'
      setNotification({ type: 'error', message: msg })
    }
  }

  async function openSeatMap(op: HistoryOperation, ticket: Tiquete) {
    const groupSeatIds = op.tiquetes
      .filter((t) => t.vuelo.id === ticket.vuelo.id && t.estado === 'ACTIVO')
      .map((t) => t.silla.id)

    setLoadingSeatMap(true)
    try {
      const seats: Silla[] = await api.get(`/sales/flights/${ticket.vuelo.id}/seats/`)
      setSeatMap(seats)
      const occupiedCount = seats.filter((s) => s.estado !== 'DISPONIBLE').length
      const availableTotal =
        ticket.vuelo.cupos_disponibles_primera + ticket.vuelo.cupos_disponibles_economica
      const reservedHoldCount = Math.max(
        0,
        ticket.vuelo.capacidad_total - occupiedCount - availableTotal
      )
      setSelectedTicket({ ticket, groupSeatIds, reservedHoldCount })
    } catch {
      setNotification({ type: 'error', message: 'Error al cargar el mapa gráfico de sillas.' })
    } finally {
      setLoadingSeatMap(false)
    }
  }

  async function handleChangeSeat(seat: Silla) {
    if (!selectedTicket) return
    setChangingSeat(true)
    try {
      await api.post(`/sales/tickets/${selectedTicket.ticket.id}/change-seat/`, {
        nueva_silla_id: seat.id,
      })
      setNotification({
        type: 'success',
        message: `¡Silla actualizada a #${seat.numero_silla} (${formatSeatCode(seat.numero_silla)})!`,
      })
      setSelectedTicket(null)
      await loadData()
      await loadHistory()
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : 'No se pudo cambiar la silla.'
      setNotification({ type: 'error', message: msg })
    } finally {
      setChangingSeat(false)
    }
  }

  if (!session.authenticated) {
    return (
      <div className="page page--narrow">
        <div className="form-container">
          <h1 className="form-title">Sesión requerida</h1>
          <p className="form-subtitle">
            Debes iniciar sesión para visualizar tu cuenta o tu historial de operaciones.
          </p>
          <Link
            to={`/login?next=${section === 'profile' ? '/perfil' : section === 'wallet' ? '/billetera' : '/mis-viajes'}`}
            className="btn btn--primary btn--full"
          >
            Iniciar sesión
          </Link>
        </div>
      </div>
    )
  }

  if (section !== 'profile' && (session.role !== 'CLIENTE' || !session.is_email_verified)) {
    return (
      <main className="commercial-wrap">
        <h1>Acceso para clientes verificados</h1>
        <p>Debes contar con una cuenta de Cliente con correo verificado para acceder a esta sección.</p>
        <Link to="/perfil" className="btn btn--primary">
          Ir a Mi cuenta
        </Link>
      </main>
    )
  }

  return (
    <main className="commercial-wrap">
      {notification && (
        <div className={`alert alert--${notification.type}`} role="status" style={{ marginBottom: '1.5rem' }}>
          <span className="alert__body">{notification.message}</span>
        </div>
      )}

      {purchaseApproval && (
        <Dialog
          title="Confirmar compra"
          onClose={() => {
            purchaseApproval.resolve(false)
            setPurchaseApproval(null)
          }}
        >
          <p>Se descontará el total cotizado de tu billetera.</p>
          <div className="movement-summary">
            <span>Total a pagar</span>
            <strong>
              {new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP' }).format(
                Number(purchaseApproval.total)
              )}
            </strong>
          </div>
          <div className="movement-summary">
            <span>Saldo disponible</span>
            <strong>
              {new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP' }).format(
                Number(purchaseApproval.balance)
              )}
            </strong>
          </div>
          <div className="form-actions">
            <button
              type="button"
              className="btn btn--primary"
              onClick={() => {
                purchaseApproval.resolve(true)
                setPurchaseApproval(null)
              }}
            >
              Confirmar compra
            </button>
            <button
              type="button"
              className="btn btn--secondary"
              onClick={() => {
                purchaseApproval.resolve(false)
                setPurchaseApproval(null)
              }}
            >
              Volver
            </button>
          </div>
        </Dialog>
      )}

      {cancelConfirmation && (
        <Dialog
          title={
            cancelConfirmation.kind === 'COMPRA' ? 'Confirmar cancelación de compra' : 'Liberar reserva'
          }
          onClose={() => setCancelConfirmation(null)}
          closeDisabled={cancelBusy}
        >
          <p>
            {cancelConfirmation.kind === 'COMPRA'
              ? `¿Confirmas cancelar ${cancelConfirmation.label}? Se liberarán las sillas y el valor pagado se abonará como reembolso en tu billetera.`
              : `¿Confirmas liberar ${cancelConfirmation.label}? Los cupos volverán a estar disponibles sin generar cargos.`}
          </p>
          <div className="form-actions">
            <button
              type="button"
              className="btn btn--danger"
              disabled={cancelBusy}
              onClick={executeCancellation}
            >
              {cancelBusy ? 'Procesando…' : 'Confirmar cancelación'}
            </button>
            <button
              type="button"
              className="btn btn--secondary"
              disabled={cancelBusy}
              onClick={() => setCancelConfirmation(null)}
            >
              Volver
            </button>
          </div>
        </Dialog>
      )}

      <div className="page-head">
        <div>
          <h1>
            {section === 'trips'
              ? 'Mi historial de viajes y operaciones'
              : section === 'wallet'
                ? 'Billetera'
                : 'Mi cuenta'}
          </h1>
          <p>
            {section === 'trips'
              ? 'Consulta, filtra y gestiona en un solo lugar tus compras, reservas y cancelaciones.'
              : section === 'wallet'
                ? 'Administra tu saldo, depósitos, retiros con segundo factor y métodos de pago.'
                : 'Consulta y actualiza tu información personal y tus preferencias de noticias.'}
          </p>
        </div>
      </div>

      {section === 'profile' && profile && (
        <>
          {profile.role === 'ADMINISTRADOR' && !profile.profile_complete && !editingProfile && (
            <div className="alert alert--warning" role="status" style={{ marginBottom: '1rem' }}>
              <span className="alert__body">
                Tu cuenta administrativa aún tiene datos personales pendientes por completar.
              </span>
              <button
                type="button"
                className="btn btn--primary btn--small"
                onClick={() => setEditingProfile(true)}
              >
                Completar registro
              </button>
            </div>
          )}

          <section className="card" style={{ marginBottom: '1.5rem' }}>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '1rem',
                marginBottom: '1.25rem',
                flexWrap: 'wrap',
              }}
            >
              {avatarUrl ? (
                <img
                  src={avatarUrl}
                  alt="Imagen de perfil"
                  style={{
                    width: 56,
                    height: 56,
                    borderRadius: '50%',
                    objectFit: 'cover',
                    border: '2px solid var(--color-primary)',
                  }}
                />
              ) : (
                <div className="tile-icon" aria-hidden="true">
                  <UserRound size={24} />
                </div>
              )}
              <div style={{ flex: 1, minWidth: 180 }}>
                <h2 style={{ margin: 0 }}>
                  {profile.first_name || profile.last_name
                    ? `${profile.first_name} ${profile.last_name}`.trim()
                    : profile.username || profile.email || 'Usuario ROOT'}
                </h2>
                <p style={{ margin: '0.25rem 0 0', color: 'var(--color-text-secondary)' }}>
                  {profile.email || 'Cuenta inicial ROOT'} · Rol: <strong>{profile.role}</strong>
                </p>
              </div>
              {profile.role === 'CLIENTE' && !profile.is_email_verified && <ResendVerification email={profile.email} />}
              {profile.is_email_verified && <span className="tag tag--success">Correo verificado</span>}
              {profile.role !== 'ROOT' && (
                <button
                  type="button"
                  className="btn btn--secondary btn--small"
                  onClick={() => {
                    syncProfileForm(profile)
                    setEditingProfile((prev) => !prev)
                  }}
                >
                  <Pencil size={15} aria-hidden="true" />{' '}
                  {editingProfile ? 'Cancelar edición' : 'Editar perfil'}
                </button>
              )}
            </div>

            {!editingProfile ? (
              <>
                <hr className="divider" />
                <div className="profile-grid">
                  <div className="profile-item">
                    <span className="profile-item__label">Nombre de usuario</span>
                    <span className="profile-item__value">{profile.username || 'No registrado'}</span>
                  </div>
                  <div className="profile-item">
                    <span className="profile-item__label">Lugar de nacimiento</span>
                    <span className="profile-item__value">
                      {profile.birth_place || 'No registrado'}
                    </span>
                  </div>
                  <div className="profile-item">
                    <span className="profile-item__label">Documento</span>
                    <span className="profile-item__value">
                      {profile.document_number
                        ? `${profile.document_type} •••• ${profile.document_number.slice(-4)}`
                        : 'No registrado'}
                    </span>
                  </div>
                  <div className="profile-item">
                    <span className="profile-item__label">Teléfono</span>
                    <span className="profile-item__value">{profile.phone || 'No registrado'}</span>
                  </div>
                </div>

                {profile.role !== 'ROOT' && (
                  <>
                    <hr className="divider" />
                    <div
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        gap: '1rem',
                        flexWrap: 'wrap',
                      }}
                    >
                      <div>
                        <strong style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}>
                          <Bell size={16} aria-hidden="true" /> Suscripción a noticias y promociones
                        </strong>
                        <p className="form-hint" style={{ margin: '0.2rem 0 0' }}>
                          {profile.news_subscribed
                            ? 'Estás suscrito: recibirás avisos de nuevas promociones y ofertas vigentes.'
                            : 'Actualmente no estás suscrito al boletín de noticias y promociones.'}
                        </p>
                      </div>
                      <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                        <Link to="/noticias" className="btn btn--secondary btn--small">
                          Ver noticias vigentes
                        </Link>
                        <button
                          type="button"
                          className={`btn ${profile.news_subscribed ? 'btn--secondary' : 'btn--primary'} btn--small`}
                          disabled={savingProfile}
                          onClick={() => handleToggleSubscription(!profile.news_subscribed)}
                        >
                          {profile.news_subscribed ? 'Cancelar suscripción' : 'Suscribirme'}
                        </button>
                      </div>
                    </div>
                  </>
                )}
              </>
            ) : (
              <form onSubmit={handleSaveProfile} style={{ marginTop: '1rem' }}>
                <hr className="divider" />
                <div className="flight-search-grid" style={{ marginBottom: '1rem' }}>
                  <div className="form-group">
                    <label className="form-label" htmlFor="prof-username">
                      Nombre de usuario
                    </label>
                    <input
                      id="prof-username"
                      className="form-input"
                      value={profileForm.username}
                      onChange={(e) => setProfileForm({ ...profileForm, username: e.target.value })}
                      required={profile.role === 'CLIENTE'}
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label" htmlFor="prof-first-name">
                      Nombres
                    </label>
                    <input
                      id="prof-first-name"
                      className="form-input"
                      value={profileForm.first_name}
                      onChange={(e) =>
                        setProfileForm({ ...profileForm, first_name: e.target.value })
                      }
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label" htmlFor="prof-last-name">
                      Apellidos
                    </label>
                    <input
                      id="prof-last-name"
                      className="form-input"
                      value={profileForm.last_name}
                      onChange={(e) =>
                        setProfileForm({ ...profileForm, last_name: e.target.value })
                      }
                      required
                    />
                  </div>
                  <CatalogueSelect
                    category="document_type"
                    label="Tipo de documento"
                    value={profileForm.document_type}
                    onChange={(code) => setProfileForm({ ...profileForm, document_type: code })}
                  />
                  <div className="form-group">
                    <label className="form-label" htmlFor="prof-doc-number">
                      Número de documento
                    </label>
                    <input
                      id="prof-doc-number"
                      className="form-input"
                      value={profileForm.document_number}
                      onChange={(e) =>
                        setProfileForm({ ...profileForm, document_number: e.target.value })
                      }
                      required={profile.role === 'CLIENTE'}
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label" htmlFor="prof-birth-date">
                      Fecha de nacimiento
                    </label>
                    <input
                      id="prof-birth-date"
                      type="date"
                      className="form-input"
                      value={profileForm.birth_date}
                      onChange={(e) =>
                        setProfileForm({ ...profileForm, birth_date: e.target.value })
                      }
                      required={profile.role === 'CLIENTE'}
                    />
                  </div>
                  <CatalogueSelect
                    category="gender"
                    label="Género"
                    value={profileForm.gender}
                    onChange={(code) => setProfileForm({ ...profileForm, gender: code })}
                  />
                  <div className="form-group">
                    <label className="form-label" htmlFor="prof-phone">
                      Teléfono
                    </label>
                    <input
                      id="prof-phone"
                      type="tel" inputMode="numeric" maxLength={10} pattern="[0-9]{10}"
                      className="form-input"
                      value={profileForm.phone}
                      onChange={(e) => setProfileForm({ ...profileForm, phone: e.target.value.replace(/[^0-9]/g, '').slice(0, 10) })}
                    />
                  </div>
                </div>

                <div style={{ marginBottom: '1rem' }}>
                  {!changingBirthPlace ? (
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
                      <span>
                        Lugar de nacimiento actual:{' '}
                        <strong>{profile.birth_place || 'No registrado'}</strong>
                      </span>
                      <button
                        type="button"
                        className="btn btn--secondary btn--small"
                        onClick={() => setChangingBirthPlace(true)}
                      >
                        Cambiar ciudad de nacimiento
                      </button>
                    </div>
                  ) : (
                    <LocationFields
                      label="Seleccionar lugar de nacimiento"
                      onChange={(cityId) =>
                        setProfileForm((prev) => ({ ...prev, birth_city_id: cityId }))
                      }
                    />
                  )}
                </div>

                <div className="form-group" style={{ marginBottom: '1rem' }}>
                  <label className="form-label" htmlFor="prof-image">
                    Actualizar imagen de perfil (opcional, JPEG/PNG/WebP máx. 2 MiB)
                  </label>
                  <input
                    id="prof-image"
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    className="form-input"
                    onChange={(e) => setProfileImageFile(e.target.files?.[0] || null)}
                  />
                </div>

                <label
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                    marginBottom: '1.25rem',
                    cursor: 'pointer',
                  }}
                >
                  <input
                    type="checkbox"
                    checked={profileForm.news_subscribed}
                    onChange={(e) =>
                      setProfileForm({ ...profileForm, news_subscribed: e.target.checked })
                    }
                  />
                  Suscribirme al sistema de noticias y promociones de vuelos
                </label>

                <div className="form-actions">
                  <button type="submit" className="btn btn--primary" disabled={savingProfile}>
                    {savingProfile ? 'Guardando cambios…' : 'Guardar perfil'}
                  </button>
                  <button
                    type="button"
                    className="btn btn--secondary"
                    disabled={savingProfile}
                    onClick={() => setEditingProfile(false)}
                  >
                    Cancelar
                  </button>
                </div>
              </form>
            )}
          </section>
        </>
      )}

      {section === 'wallet' && session.role === 'CLIENTE' && session.is_email_verified && (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
            gap: '1.5rem',
            marginBottom: '2rem',
          }}
        >
          <WalletPanel />
        </div>
      )}

      {section === 'profile' && session.role === 'ROOT' && (
        <section className="form-container" style={{ maxWidth: '680px', margin: '2rem 0' }}>
          <h2 className="form-title" style={{ fontSize: '1.4rem' }}>
            Cambiar mi contraseña
          </h2>
          <p className="form-subtitle">
            Este cambio invalida todas las sesiones ROOT existentes, incluida esta. Después tendrás
            que iniciar sesión manualmente con la nueva contraseña.
          </p>
          {passwordError && (
            <div className="alert alert--error" role="alert" style={{ marginBottom: '1rem' }}>
              <span className="alert__body">{passwordError}</span>
            </div>
          )}
          <form onSubmit={handleRootPasswordChange} noValidate>
            {(
              [
                ['current_password', 'Contraseña actual', 'current'],
                ['password', 'Nueva contraseña', 'next'],
                ['password_confirmation', 'Confirmar nueva contraseña', 'confirmation'],
              ] as const
            ).map(([field, label, visibilityKey]) => (
              <div className="form-group" style={{ marginBottom: '1rem' }} key={field}>
                <label className="form-label" htmlFor={`root-password-${field}`}>
                  {label}
                  <span className="form-label__required">*</span>
                </label>
                <div className="password-wrapper">
                  <input
                    id={`root-password-${field}`}
                    type={passwordVisibility[visibilityKey] ? 'text' : 'password'}
                    className="form-input"
                    value={rootPassword[field]}
                    onChange={(event) => updateRootPassword(field, event.target.value)}
                    autoComplete={
                      field === 'current_password' ? 'current-password' : 'new-password'
                    }
                    required
                    minLength={field === 'current_password' ? undefined : 12}
                    aria-describedby={field === 'password' ? 'root-password-policy' : undefined}
                  />
                  <button
                    type="button"
                    className="password-toggle"
                    onClick={() =>
                      setPasswordVisibility((current) => ({
                        ...current,
                        [visibilityKey]: !current[visibilityKey],
                      }))
                    }
                    aria-label={
                      passwordVisibility[visibilityKey]
                        ? 'Ocultar contraseña'
                        : 'Mostrar contraseña'
                    }
                  >
                    {passwordVisibility[visibilityKey] ? 'Ocultar' : 'Ver'}
                  </button>
                </div>
                {field === 'password' && (
                  <span id="root-password-policy" className="form-hint">
                    Mínimo 12 caracteres. También se aplican los validadores locales de seguridad.
                  </span>
                )}
              </div>
            ))}
            <button
              type="submit"
              className="btn btn--primary"
              disabled={
                passwordBusy ||
                !rootPassword.current_password ||
                !rootPassword.password ||
                !rootPassword.password_confirmation
              }
            >
              {passwordBusy ? 'Cambiando contraseña...' : 'Cambiar contraseña'}
            </button>
          </form>
        </section>
      )}

      {section === 'trips' && session.role === 'CLIENTE' && session.is_email_verified && (
        <>
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: '0.75rem',
              flexWrap: 'wrap',
              marginBottom: '1.25rem',
            }}
          >
            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }} role="tablist" aria-label="Categorías del historial">
              {(
                [
                  ['TODAS', 'Todas las operaciones'],
                  ['COMPRAS', 'Compras'],
                  ['RESERVAS', 'Reservas'],
                  ['CANCELACIONES', 'Cancelaciones y vencidas'],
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
            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
              <Link className="btn btn--secondary btn--small" to="/cancelaciones">
                Resoluciones de aerolínea
              </Link>
              <Link className="btn btn--primary btn--small" to="/check-in">
                Check-in y pasabordo
              </Link>
            </div>
          </div>

          {/* Barra de filtros HU-015 */}
          <section className="card" style={{ marginBottom: '1.5rem', padding: '1rem 1.25rem' }}>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.4rem',
                fontWeight: 700,
                marginBottom: '0.75rem',
              }}
            >
              <Filter size={16} aria-hidden="true" /> Filtrar historial
            </div>
            <div className="flight-search-grid">
              <div className="form-group">
                <label className="form-label" htmlFor="hist-estado">
                  Estado
                </label>
                <select
                  id="hist-estado"
                  className="form-select"
                  value={estadoFiltro}
                  onChange={(e) => setEstadoFiltro(e.target.value)}
                >
                  <option value="">Todos los estados</option>
                  <option value="CONFIRMADA">Confirmada (compra)</option>
                  <option value="VIGENTE">Vigente (reserva)</option>
                  <option value="COMPRADA">Convertida en compra</option>
                  <option value="CANCELADA">Cancelada</option>
                  <option value="VENCIDA">Vencida</option>
                </select>
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="hist-vuelo">
                  Vuelo, ruta o localizador
                </label>
                <input
                  id="hist-vuelo"
                  className="form-input"
                  placeholder="Ej. XX0001, Bogotá o ABC123"
                  value={vueloFiltro}
                  onChange={(e) => setVueloFiltro(e.target.value)}
                />
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="hist-desde">
                  Desde fecha
                </label>
                <input
                  id="hist-desde"
                  type="date"
                  className="form-input"
                  value={fechaDesde}
                  onChange={(e) => setFechaDesde(e.target.value)}
                />
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="hist-hasta">
                  Hasta fecha
                </label>
                <input
                  id="hist-hasta"
                  type="date"
                  className="form-input"
                  value={fechaHasta}
                  onChange={(e) => setFechaHasta(e.target.value)}
                />
              </div>
            </div>
            {(estadoFiltro || fechaDesde || fechaHasta || vueloFiltro) && (
              <button
                type="button"
                className="btn btn--secondary btn--small"
                style={{ marginTop: '0.75rem' }}
                onClick={() => {
                  setEstadoFiltro('')
                  setFechaDesde('')
                  setFechaHasta('')
                  setVueloFiltro('')
                }}
              >
                Limpiar filtros
              </button>
            )}
          </section>

          {loading || loadingSeatMap ? (
            <p role="status">Cargando historial de operaciones…</p>
          ) : historyItems.length === 0 ? (
            <div className="empty-state">
              <strong>No se encontraron operaciones con los criterios seleccionados.</strong>
              <p>Explora nuestros vuelos disponibles o limpia los filtros activos.</p>
              <Link to="/vuelos" className="btn btn--primary">
                Buscar vuelos
              </Link>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              {historyItems.map((op) => {
                const isPurchase = op.operation_type === 'COMPRA'
                const formattedTotal = new Intl.NumberFormat('es-CO', {
                  style: 'currency',
                  currency: 'COP',
                }).format(Number(op.valor_total))

                return (
                  <article
                    key={`${op.operation_type}-${op.id}`}
                    style={{
                      background: 'white',
                      padding: '1.35rem',
                      borderRadius: '0.75rem',
                      border: '1px solid #e2e8f0',
                      boxShadow: '0 2px 4px rgba(0,0,0,0.04)',
                    }}
                  >
                    <div
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'flex-start',
                        gap: '1rem',
                        flexWrap: 'wrap',
                        borderBottom: '1px solid #f1f5f9',
                        paddingBottom: '0.85rem',
                        marginBottom: '1rem',
                      }}
                    >
                      <div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
                          <span className="tag">
                            {isPurchase ? 'Compra' : 'Reserva temporal'}
                          </span>
                          {op.localizador && (
                            <span>
                              Código de reserva:{' '}
                              <strong
                                style={{
                                  fontSize: '1.15rem',
                                  color: 'var(--color-primary)',
                                  letterSpacing: '1.5px',
                                }}
                              >
                                {op.localizador}
                              </strong>
                            </span>
                          )}
                          <span style={{ fontSize: '0.85rem', color: '#64748b' }}>
                            · {new Date(op.fecha_operacion).toLocaleString('es-CO')}
                          </span>
                        </div>
                        <div style={{ marginTop: '0.35rem', fontWeight: 600 }}>
                          {op.vuelos.map((v) => (
                            <span key={v.id} style={{ marginRight: '0.9rem' }}>
                              <PlaneTakeoff size={15} aria-hidden="true" style={{ verticalAlign: 'middle' }} />{' '}
                              {v.codigo_vuelo}: {v.origen} → {v.destino} ({v.fecha_salida}{' '}
                              {v.hora_salida.slice(0, 5)}) [{v.estado}]
                            </span>
                          ))}
                        </div>
                        {!isPurchase && op.limite_vigencia && op.estado === 'VIGENTE' && (
                          <div style={{ fontSize: '0.85rem', color: '#b45309', marginTop: '0.25rem' }}>
                            Vigente para comprar hasta:{' '}
                            <strong>{new Date(op.limite_vigencia).toLocaleString('es-CO')}</strong>
                          </div>
                        )}
                      </div>

                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', flexWrap: 'wrap' }}>
                        <strong style={{ fontSize: '1.05rem' }}>{formattedTotal}</strong>
                        <span
                          className={`tag tag--${
                            op.estado === 'CONFIRMADA' || op.estado === 'COMPRADA'
                              ? 'success'
                              : op.estado === 'VIGENTE'
                                ? 'warning'
                                : 'danger'
                          }`}
                        >
                          {op.estado}
                        </span>

                        {op.can_purchase && (
                          <button
                            type="button"
                            className="btn btn--primary btn--small"
                            onClick={() => handlePayReservation(op.id)}
                          >
                            <Wallet size={15} aria-hidden="true" /> Comprar ahora
                          </button>
                        )}

                        {op.can_checkin && (
                          <Link to="/check-in" className="btn btn--primary btn--small">
                            Realizar check-in
                          </Link>
                        )}

                        {op.can_cancel && (
                          <button
                            type="button"
                            className="btn btn--secondary btn--small"
                            style={{ color: '#dc2626', borderColor: '#fca5a5' }}
                            onClick={() =>
                              setCancelConfirmation({
                                kind: op.operation_type,
                                id: op.id,
                                label: isPurchase
                                  ? `la compra ${op.localizador}`
                                  : `la reserva #${op.id}`,
                              })
                            }
                          >
                            {isPurchase ? 'Cancelar y reembolsar' : 'Cancelar reserva'}
                          </button>
                        )}

                        {op.pending_resolutions.length > 0 && (
                          <span role="status" className="form-hint">
                            {op.pending_resolutions.map((resId) => (
                              <Link
                                key={resId}
                                to={`/cancelaciones/${resId}`}
                                className="btn btn--secondary btn--small"
                              >
                                Resolver afectación de vuelo
                              </Link>
                            ))}
                          </span>
                        )}
                      </div>
                    </div>

                    {isPurchase ? (
                      <div
                        style={{
                          display: 'grid',
                          gridTemplateColumns: 'repeat(auto-fill, minmax(275px, 1fr))',
                          gap: '0.85rem',
                        }}
                      >
                        {op.tiquetes.map((t) => (
                          <div
                            key={t.id}
                            style={{
                              background: '#f8fafc',
                              padding: '0.9rem',
                              borderRadius: '0.5rem',
                              border: '1px solid #cbd5e1',
                            }}
                          >
                            <div
                              style={{
                                display: 'flex',
                                justifyContent: 'space-between',
                                alignItems: 'center',
                                gap: '0.5rem',
                              }}
                            >
                              <strong style={{ color: '#0f172a' }}>
                                {t.viajero.nombres} {t.viajero.apellidos}
                              </strong>
                              <span
                                className={`tag tag--${t.estado_checkin === 'CONFIRMADO' ? 'success' : 'warning'}`}
                              >
                                Check-in: {t.estado_checkin}
                              </span>
                            </div>
                            <div style={{ fontSize: '0.83rem', color: '#475569', marginTop: '0.25rem' }}>
                              Vuelo {t.vuelo.codigo_vuelo} ({t.vuelo.origen} → {t.vuelo.destino})
                            </div>
                            <div style={{ fontSize: '0.83rem', color: '#475569' }}>
                              Clase: {t.clase === 'PRIMERA_CLASE' ? 'Primera Clase' : 'Económica'} ·
                              Estado tiquete: <strong>{t.estado}</strong>
                            </div>
                            <div
                              style={{
                                marginTop: '0.6rem',
                                display: 'flex',
                                justifyContent: 'space-between',
                                alignItems: 'center',
                                flexWrap: 'wrap',
                                gap: '0.4rem',
                              }}
                            >
                              <span className="ticket-seat-label">
                                <Armchair aria-hidden="true" size={16} /> Silla #{t.silla.numero_silla}{' '}
                                ({formatSeatCode(t.silla.numero_silla)})
                              </span>
                              <div style={{ display: 'flex', gap: '0.35rem', flexWrap: 'wrap' }}>
                                {t.can_change_seat && (
                                  <button
                                    type="button"
                                    onClick={() => openSeatMap(op, t)}
                                    className="btn btn--secondary btn--small"
                                  >
                                    Cambiar silla
                                  </button>
                                )}
                                {t.can_download_boarding_pass && (
                                  <button
                                    type="button"
                                    onClick={() => handleDownloadBoardingPass(t.id)}
                                    className="btn btn--primary btn--small"
                                  >
                                    <Download size={14} aria-hidden="true" /> Pasabordo PDF
                                  </button>
                                )}
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div style={{ fontSize: '0.88rem', color: '#475569' }}>
                        <strong>Viajeros incluidos ({op.viajeros.length}):</strong>{' '}
                        {op.viajeros.map((v) => `${v.nombres} ${v.apellidos}`).join(', ')} · Clase:{' '}
                        <strong>
                          {op.clase === 'PRIMERA_CLASE' ? 'Primera Clase' : 'Económica'}
                        </strong>{' '}
                        (silla numerada se asigna al confirmar compra).
                      </div>
                    )}
                  </article>
                )
              })}
            </div>
          )}

          {selectedTicket && (
            <Dialog
              title={`Mapa de cabina · Vuelo ${selectedTicket.ticket.vuelo.codigo_vuelo}`}
              onClose={() => setSelectedTicket(null)}
              closeDisabled={changingSeat}
            >
              <p style={{ fontSize: '0.9rem', color: '#475569', marginTop: 0 }}>
                Pasajero:{' '}
                <strong>
                  {selectedTicket.ticket.viajero.nombres} {selectedTicket.ticket.viajero.apellidos}
                </strong>
                . Selecciona una silla disponible de tu clase adquirida.
              </p>
              <CabinSeatMap
                seats={seatMap}
                ticketClass={selectedTicket.ticket.clase}
                currentSeatId={selectedTicket.ticket.silla.id}
                groupSeatIds={selectedTicket.groupSeatIds}
                reservedHoldCount={selectedTicket.reservedHoldCount}
                busy={changingSeat}
                onConfirmSeat={handleChangeSeat}
              />
            </Dialog>
          )}
        </>
      )}
    </main>
  )
}
