import { useEffect, useRef, useState } from 'react'
import { MessageCircle } from 'lucide-react'
import { ApiError } from '../../api'
import { chatbotApi } from './chatbotApi'
import ChatPanel from './ChatPanel'
import type { ChatResponse, Message, Suggestion } from './types'
import './chatbot.css'
interface Session { authenticated: boolean; role: string | null; is_email_verified: boolean }
export default function ChatWidget({ session }: { session: Session }) {
  const [open, setOpen] = useState(false)
  const [messages, setMessages] = useState<Message[]>([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const lock = useRef(false)
  const launcher = useRef<HTMLButtonElement>(null)
  const generation = useRef(0)
  const sequence = useRef(0)
  const retry = useRef<() => Promise<ChatResponse>>(chatbotApi.options)
  const allowed = !session.authenticated || session.role === 'CLIENTE'
  useEffect(() => { generation.current++; lock.current = false; setBusy(false); setMessages([]); setError(''); setOpen(false) }, [session.authenticated, session.role])
  async function request(call: () => Promise<ChatResponse>, userText?: string) {
    if (!allowed || lock.current) return
    lock.current = true; setBusy(true); setError(''); retry.current = call
    const current = generation.current
    if (userText) setMessages(prev => [...prev.slice(-39), { id: ++sequence.current, role: 'user', text: /(?:contrase[ñn]a|password|\botp\b|\bcvv\b|\b\d{6,}\b)/i.test(userText) ? 'Mensaje omitido para proteger tus datos.' : userText }])
    try {
      const result = await call()
      if (current !== generation.current) return
      setMessages(prev => [...prev.slice(-39), { id: ++sequence.current, role: 'assistant', text: result.message, response: result }])
    } catch (err) {
      if (current !== generation.current) return
      setError(err instanceof ApiError && err.status === 429 ? 'Alcanzaste el límite de mensajes. Espera un minuto antes de reintentar.' : 'El asistente no está disponible. Puedes reintentar o usar la búsqueda de vuelos.')
    } finally { if (current === generation.current) { lock.current = false; setBusy(false) } }
  }
  function close() { setOpen(false); launcher.current?.focus() }
  function show() { setOpen(true); if (!messages.length) void request(chatbotApi.options) }
  function select(s: Suggestion) { void request(() => chatbotApi.message({ selection_id: s.selection_id }), s.label) }
  if (!allowed) return null
  return <aside className="chat-widget" data-chatbot="true">
    {open && <ChatPanel messages={messages} busy={busy} error={error} authenticated={session.authenticated} onClose={close} onSend={text => void request(() => chatbotApi.message({ message: text }), text)} onSelect={select} onReset={() => { if (!lock.current) { setMessages([]); void request(chatbotApi.reset) } }} onRetry={() => void request(retry.current)} />}
    <button className="chat-launcher" ref={launcher} aria-label={open ? 'Minimizar asistente de Alas' : 'Abrir asistente de Alas'} aria-expanded={open} aria-controls="alas-chat-panel" onClick={open ? close : show}><MessageCircle size={24} /><span>Asistente</span></button>
  </aside>
}
