import type { Message } from './types'
export default function ChatMessage({ message }: { message: Message }) {
  return <div className={`chat-bubble chat-bubble--${message.role}`}><span className="sr-only">{message.role === 'assistant' ? 'Asistente: ' : 'Tú: '}</span>{message.text}</div>
}
