import { useState, type FormEvent } from 'react'
import { api, ApiError } from '../api'
export default function ResendVerification({
  email: accountEmail,
}: {
  email?: string | null
}) {
  const [email, setEmail] = useState('')
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  async function resend(event: FormEvent) {
    event.preventDefault()
    if (busy) return
    setBusy(true)
    setMessage('')
    try {
      await api.post('/auth/resend-verification/', {
        email: accountEmail || email,
      })
      setMessage(
        'Si el correo corresponde a una cuenta pendiente de verificación, recibirás un nuevo enlace.',
      )
    } catch (error) {
      setMessage(
        error instanceof ApiError && error.status === 429
          ? 'Espera antes de solicitar otro enlace de verificación.'
          : error instanceof ApiError
            ? error.message
            : 'No fue posible solicitar el enlace. Intenta nuevamente.',
      )
    } finally {
      setBusy(false)
    }
  }
  return (
    <form onSubmit={resend}>
      {!accountEmail && (
        <label className="form-group">
          Correo electrónico
          <input
            className="form-input"
            type="email"
            maxLength={254}
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </label>
      )}
      <button className="btn btn--secondary" disabled={busy} type="submit">
        {busy ? 'Solicitando…' : 'Reenviar verificación'}
      </button>
      {message && <p role="status">{message}</p>}
    </form>
  )
}
