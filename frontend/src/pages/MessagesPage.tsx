import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { MessageSquare, Plus, RefreshCw, Send } from 'lucide-react'
import { api, ApiError } from '../api'

interface ThreadMessage {
  id: number
  remitente_id: number
  remitente_nombre: string
  remitente_rol: string
  es_administrador: boolean
  contenido: string
  enviado_en: string
  leido_en: string | null
}

interface ThreadSummary {
  id: number
  asunto: string
  estado: 'ABIERTA' | 'RESPONDIDA' | 'CERRADA'
  vuelo: number | null
  codigo_vuelo: string | null
  usuario_id: number
  usuario_nombre: string
  usuario_correo: string
  creada_en: string
  actualizada_en: string
  ultimo_mensaje: string
  mensajes_sin_leer: number
}

interface ThreadDetail extends ThreadSummary {
  mensajes: ThreadMessage[]
}

interface MessagesPageProps {
  session: {
    authenticated: boolean
    role: string | null
    is_email_verified: boolean
  }
}

export default function MessagesPage({ session }: MessagesPageProps) {
  const listGeneration = useRef(0)
  const detailGeneration = useRef(0)
  const selectedRef = useRef<number | null>(null)
  const [detailLoading, setDetailLoading] = useState(false)
  const [threads, setThreads] = useState<ThreadSummary[]>([])
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [activeThread, setActiveThread] = useState<ThreadDetail | null>(null)
  const [estadoFiltro, setEstadoFiltro] = useState('')
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const [creating, setCreating] = useState(false)
  const [newSubject, setNewSubject] = useState('')
  const [newBody, setNewBody] = useState('')
  const [replyText, setReplyText] = useState('')

  const loadThreads = useCallback(async () => {
    if (!session.authenticated || session.role === 'ROOT') return
    const current = ++listGeneration.current
    setLoading(true)
    setError('')
    try {
      const qs = estadoFiltro ? `?estado=${estadoFiltro}` : ''
      const data: ThreadSummary[] = await api.get(`/communications/conversations/${qs}`)
      if (current !== listGeneration.current) return
      setThreads(data)
      setSelectedId(previous => data.some(item => item.id === previous) ? previous : data[0]?.id ?? null)
    } catch (err) {
      if (current !== listGeneration.current) return
      setError(err instanceof ApiError ? err.message : 'No fue posible cargar tus conversaciones.')
    } finally {
      if (current === listGeneration.current) setLoading(false)
    }
  }, [session.authenticated, session.role, estadoFiltro])

  const loadThreadDetail = useCallback(async (id: number) => {
    const current = ++detailGeneration.current
    setActiveThread(null)
    setDetailLoading(true)
    setError('')
    try {
      const detail: ThreadDetail = await api.get(`/communications/conversations/${id}/`)
      if (current !== detailGeneration.current || selectedRef.current !== id) return
      setActiveThread(detail)
      setThreads((prev) =>
        prev.map((item) => (item.id === id ? { ...item, mensajes_sin_leer: 0 } : item))
      )
    } catch (err) {
      if (current !== detailGeneration.current) return
      setError(err instanceof ApiError ? err.message : 'No se pudo abrir el hilo seleccionado.')
    } finally {
      if (current === detailGeneration.current) setDetailLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadThreads()
    return () => { ++listGeneration.current }
  }, [loadThreads])

  useEffect(() => {
    selectedRef.current = selectedId
    setActiveThread(null)
    setReplyText('')
    if (selectedId !== null && !creating) {
      void loadThreadDetail(selectedId)
    }
    return () => { ++detailGeneration.current }
  }, [selectedId, creating, loadThreadDetail])

  async function handleCreateThread(e: FormEvent) {
    e.preventDefault()
    if (!newSubject.trim() || !newBody.trim()) return
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const created: ThreadDetail = await api.post('/communications/conversations/', {
        asunto: newSubject.trim(),
        contenido: newBody.trim(),
      })
      setNewSubject('')
      setNewBody('')
      setCreating(false)
      setActiveThread(created)
      setSelectedId(created.id)
      setNotice('Tu mensaje fue enviado y quedó registrado para atención de los administradores.')
      await loadThreads()
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'No se pudo enviar tu consulta.')
    } finally {
      setBusy(false)
    }
  }

  async function handleSendReply(e: FormEvent) {
    e.preventDefault()
    if (busy || detailLoading || !activeThread || activeThread.id !== selectedId || !replyText.trim()) return
    const threadId = activeThread.id
    const generation = detailGeneration.current
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await api.post(`/communications/conversations/${threadId}/messages/`, {
        contenido: replyText.trim(),
      })
      if (selectedRef.current !== threadId || generation !== detailGeneration.current) return
      setReplyText('')
      await loadThreadDetail(threadId)
      await loadThreads()
    } catch (err) {
      if (selectedRef.current !== threadId || generation !== detailGeneration.current) return
      setError(err instanceof ApiError ? err.message : 'No se pudo enviar el mensaje.')
    } finally {
      setBusy(false)
    }
  }

  if (!session.authenticated) {
    return (
      <div className="page page--narrow">
        <div className="form-container">
          <h1 className="form-title">Autenticación requerida</h1>
          <p className="form-subtitle">
            El uso de la mensajería con administradores exige iniciar sesión con una cuenta
            registrada.
          </p>
          <Link to="/login?next=/mensajes" className="btn btn--primary btn--full">
            Iniciar sesión
          </Link>
        </div>
      </div>
    )
  }

  if (session.role === 'ROOT') {
    return (
      <main className="commercial-wrap">
        <h1>Mensajería operativa</h1>
        <p>La atención de mensajería corresponde a cuentas con rol Cliente o Administrador.</p>
        <Link to="/administradores" className="btn btn--primary">
          Volver a Administradores
        </Link>
      </main>
    )
  }

  const isAdmin = session.role === 'ADMINISTRADOR'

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
            <MessageSquare size={26} aria-hidden="true" style={{ verticalAlign: 'middle' }} />{' '}
            {isAdmin ? 'Atención de mensajería de usuarios' : 'Mensajería con administradores'}
          </h1>
          <p>
            {isAdmin
              ? 'Consulta las solicitudes enviadas por usuarios registrados y responde en cada hilo.'
              : 'Envía tus dudas o solicitudes al equipo administrativo y consulta sus respuestas en el mismo hilo.'}
          </p>
        </div>

        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
          <button
            type="button"
            className="btn btn--secondary btn--small"
            onClick={() => {
              loadThreads()
              if (selectedId !== null) loadThreadDetail(selectedId)
            }}
          >
            <RefreshCw size={15} aria-hidden="true" /> Actualizar
          </button>
          {!isAdmin && (
            <button
              type="button"
              className="btn btn--primary btn--small"
              onClick={() => setCreating(true)}
            >
              <Plus size={15} aria-hidden="true" /> Nueva conversación
            </button>
          )}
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

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(290px, 1fr))',
          gap: '1.25rem',
          alignItems: 'start',
        }}
      >
        {/* Columna de hilos */}
        <section className="card" style={{ padding: '1rem' }} aria-label="Conversaciones">
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: '0.5rem',
              marginBottom: '0.85rem',
            }}
          >
            <strong>Conversaciones ({threads.length})</strong>
            <select
              aria-label="Filtrar conversaciones por estado"
              className="form-select"
              style={{ width: 'auto', padding: '0.3rem 0.6rem', fontSize: '0.85rem' }}
              value={estadoFiltro}
              onChange={(e) => setEstadoFiltro(e.target.value)}
            >
              <option value="">Todas</option>
              <option value="ABIERTA">Abiertas</option>
              <option value="RESPONDIDA">Respondidas</option>
            </select>
          </div>

          {loading ? (
            <p>Cargando conversaciones…</p>
          ) : threads.length === 0 ? (
            <p style={{ color: '#64748b', fontSize: '0.9rem' }}>
              {isAdmin
                ? 'No hay conversaciones registradas para este filtro.'
                : 'Aún no has iniciado conversaciones. Pulsa «Nueva conversación» para escribirnos.'}
            </p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {threads.map((t) => {
                const active = !creating && selectedId === t.id
                return (
                  <button
                    key={t.id}
                    type="button"
                    onClick={() => {
                      if (!creating && selectedRef.current === t.id) return
                      setCreating(false)
                      ++detailGeneration.current
                      selectedRef.current = t.id
                      setActiveThread(null)
                      setSelectedId(t.id)
                    }}
                    style={{
                      textAlign: 'left',
                      padding: '0.75rem',
                      borderRadius: '0.5rem',
                      border: active ? '2px solid var(--color-primary)' : '1px solid #e2e8f0',
                      background: active ? '#f5f3ff' : '#ffffff',
                      cursor: 'pointer',
                    }}
                  >
                    <div
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        gap: '0.4rem',
                      }}
                    >
                      <strong style={{ fontSize: '0.95rem', color: '#0f172a' }}>{t.asunto}</strong>
                      <span
                        className={`tag tag--${t.estado === 'RESPONDIDA' ? 'success' : 'warning'}`}
                      >
                        {t.estado}
                      </span>
                    </div>
                    {isAdmin && (
                      <div style={{ fontSize: '0.78rem', color: '#475569', marginTop: '0.2rem' }}>
                        Cliente: {t.usuario_nombre} ({t.usuario_correo})
                      </div>
                    )}
                    <div
                      style={{
                        fontSize: '0.82rem',
                        color: '#64748b',
                        marginTop: '0.25rem',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap',
                      }}
                    >
                      {t.ultimo_mensaje}
                    </div>
                    <div
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        marginTop: '0.35rem',
                        fontSize: '0.75rem',
                        color: '#94a3b8',
                      }}
                    >
                      <span>{new Date(t.actualizada_en).toLocaleString('es-CO')}</span>
                      {t.mensajes_sin_leer > 0 && (
                        <span className="tag tag--success">
                          {t.mensajes_sin_leer} {t.mensajes_sin_leer === 1 ? 'nuevo' : 'nuevos'}
                        </span>
                      )}
                    </div>
                  </button>
                )
              })}
            </div>
          )}
        </section>

        {/* Panel derecho: Nueva conversación o hilo activo */}
        <section className="card" style={{ padding: '1.25rem' }}>
          {creating && !isAdmin ? (
            <form onSubmit={handleCreateThread}>
              <h2 style={{ marginTop: 0, fontSize: '1.2rem' }}>Nueva consulta a administradores</h2>
              <div className="form-group" style={{ marginBottom: '1rem' }}>
                <label className="form-label" htmlFor="msg-subject">
                  Asunto
                </label>
                <input
                  id="msg-subject"
                  className="form-input"
                  maxLength={120}
                  placeholder="Ej. Consulta sobre equipaje o cambio en vuelo XX0001"
                  value={newSubject}
                  onChange={(e) => setNewSubject(e.target.value)}
                  required
                />
              </div>
              <div className="form-group" style={{ marginBottom: '1rem' }}>
                <label className="form-label" htmlFor="msg-body">
                  Mensaje
                </label>
                <textarea
                  id="msg-body"
                  className="form-input"
                  rows={5}
                  placeholder="Describe tu solicitud para que un administrador te responda en este mismo hilo…"
                  value={newBody}
                  onChange={(e) => setNewBody(e.target.value)}
                  required
                />
              </div>
              <div className="form-actions">
                <button type="submit" className="btn btn--primary" disabled={busy}>
                  <Send size={15} aria-hidden="true" />{' '}
                  {busy ? 'Enviando…' : 'Enviar mensaje'}
                </button>
                <button
                  type="button"
                  className="btn btn--secondary"
                  disabled={busy}
                  onClick={() => setCreating(false)}
                >
                  Cancelar
                </button>
              </div>
            </form>
          ) : detailLoading ? <p>Cargando conversación…</p> : activeThread && activeThread.id === selectedId ? (
            <div>
              <div
                style={{
                  borderBottom: '1px solid #e2e8f0',
                  paddingBottom: '0.75rem',
                  marginBottom: '1rem',
                }}
              >
                <h2 style={{ margin: 0, fontSize: '1.2rem' }}>{activeThread.asunto}</h2>
                <span style={{ fontSize: '0.82rem', color: '#64748b' }}>
                  Iniciada el {new Date(activeThread.creada_en).toLocaleString('es-CO')}
                  {isAdmin
                    ? ` · Usuario: ${activeThread.usuario_nombre} (${activeThread.usuario_correo})`
                    : ''}
                </span>
              </div>

              <div
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '0.75rem',
                  maxHeight: '380px',
                  overflowY: 'auto',
                  padding: '0.5rem 0.25rem',
                  marginBottom: '1rem',
                }}
              >
                {activeThread.mensajes.map((m) => {
                  const isOwn = isAdmin ? m.es_administrador : !m.es_administrador
                  return (
                    <div
                      key={m.id}
                      style={{
                        alignSelf: isOwn ? 'flex-end' : 'flex-start',
                        maxWidth: '85%',
                        background: isOwn ? '#ede9fe' : '#f1f5f9',
                        border: `1px solid ${isOwn ? '#c4b5fd' : '#cbd5e1'}`,
                        borderRadius: '0.75rem',
                        padding: '0.75rem 0.95rem',
                      }}
                    >
                      <div
                        style={{
                          fontSize: '0.76rem',
                          fontWeight: 700,
                          color: m.es_administrador ? 'var(--color-primary)' : '#334155',
                          marginBottom: '0.25rem',
                        }}
                      >
                        {m.es_administrador ? `Administrador · ${m.remitente_nombre}` : m.remitente_nombre}{' '}
                        ·{' '}
                        <span style={{ fontWeight: 400, color: '#64748b' }}>
                          {new Date(m.enviado_en).toLocaleString('es-CO')}
                        </span>
                      </div>
                      <div style={{ whiteSpace: 'pre-wrap', fontSize: '0.92rem', color: '#0f172a' }}>
                        {m.contenido}
                      </div>
                    </div>
                  )
                })}
              </div>

              {activeThread.estado !== 'CERRADA' && (
                <form onSubmit={handleSendReply} style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
                  <input
                    aria-label="Escribe un mensaje en la conversación"
                    className="form-input"
                    style={{ flex: 1, minWidth: '220px' }}
                    placeholder={
                      isAdmin
                        ? 'Escribe tu respuesta para el usuario (se notificará por correo)…'
                        : 'Escribe un mensaje en este hilo…'
                    }
                    value={replyText}
                    onChange={(e) => setReplyText(e.target.value)}
                    required
                  />
                  <button
                    type="submit"
                    className="btn btn--primary"
                    disabled={busy || detailLoading || activeThread.id !== selectedId || !replyText.trim()}
                  >
                    <Send size={15} aria-hidden="true" /> {busy ? 'Enviando…' : 'Enviar'}
                  </button>
                </form>
              )}
            </div>
          ) : (
            <p style={{ color: '#64748b' }}>
              Selecciona una conversación de la lista o inicia una nueva consulta.
            </p>
          )}
        </section>
      </div>
    </main>
  )
}
