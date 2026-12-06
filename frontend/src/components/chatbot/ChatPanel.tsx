import { useEffect, useRef, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { Minus, RotateCcw, Send, X } from 'lucide-react'
import ChatMessage from './ChatMessage'
import ChatSuggestions from './ChatSuggestions'
import ChatAction from './ChatAction'
import type { Message, Suggestion } from './types'
interface Props { messages: Message[]; busy: boolean; error: string; authenticated: boolean; onClose: () => void; onSend: (text: string) => void; onSelect: (s: Suggestion) => void; onReset: () => void; onRetry: () => void }
export default function ChatPanel(p: Props) {
  const input = useRef<HTMLInputElement>(null)
  const log = useRef<HTMLDivElement>(null)
  useEffect(() => { if (!p.busy) input.current?.focus() }, [p.busy])
  useEffect(() => { if (log.current) log.current.scrollTop = log.current.scrollHeight }, [p.messages, p.busy, p.error])
  const latest = p.messages.at(-1)?.response
  function submit(event: FormEvent) {
    event.preventDefault()
    const text = input.current?.value.trim()
    if (!text || p.busy) return
    p.onSend(text)
    if (input.current) input.current.value = ''
  }
  return <section id="alas-chat-panel" className="chat-panel" role="region" aria-label="Asistente de Alas" onKeyDown={e => { if (e.key === 'Escape') { e.stopPropagation(); p.onClose() } }}>
    <header className="chat-header"><strong>Alas · Tu asistente</strong><button type="button" aria-label="Reiniciar conversación" disabled={p.busy} onClick={p.onReset}><RotateCcw size={18} /></button><button type="button" aria-label="Minimizar asistente" onClick={p.onClose}><Minus size={18} /></button><button type="button" aria-label="Cerrar asistente" onClick={p.onClose}><X size={18} /></button></header>
    <div ref={log} className="chat-log" role="log" aria-live="polite" aria-relevant="additions" aria-busy={p.busy}>
      {p.messages.map(m => <ChatMessage key={m.id} message={m} />)}
      {p.busy && <p role="status">Preparando respuesta…</p>}
      {p.error && <div className="chat-error" role="alert"><p>{p.error}</p><button type="button" onClick={p.onRetry} disabled={p.busy}>Reintentar</button></div>}
    </div>
    {latest?.action && <ChatAction action={latest.action} onNavigate={p.onClose} />}
    {latest && <ChatSuggestions suggestions={latest.suggestions} disabled={p.busy || !!p.error} onSelect={p.onSelect} />}
    <form className="chat-input" onSubmit={submit}><label className="sr-only" htmlFor="alas-chat-input">Mensaje para el asistente</label><input id="alas-chat-input" ref={input} maxLength={500} placeholder="¿En qué podemos ayudarte?" autoComplete="off" disabled={p.busy} /><button type="submit" aria-label="Enviar mensaje" disabled={p.busy}><Send size={19} /></button></form>
    <footer className="chat-footer"><Link to="/vuelos" onClick={p.onClose}>Buscar vuelos</Link>{p.authenticated ? <Link to="/mensajes" onClick={p.onClose}>Contactar soporte</Link> : <span>Para contactar administradores, <Link to="/login" onClick={p.onClose}>inicia sesión</Link> o <Link to="/registro" onClick={p.onClose}>regístrate</Link>.</span>}</footer>
  </section>
}
