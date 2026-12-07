import { useRef } from 'react'
import { api, ApiError } from './api'

export class OperationPendingError extends Error {}
interface PendingOperation {
  fingerprint: string
  key: string
  acceptedTotal?: string
}
async function operationIdentity(type: string, payload: unknown) {
  const profile: unknown = await api.get('/auth/profile/')
  if (
    !profile ||
    typeof profile !== 'object' ||
    !('id' in profile) ||
    typeof profile.id !== 'number' ||
    !Number.isSafeInteger(profile.id) ||
    profile.id <= 0
  ) {
    throw new OperationPendingError(
      'Consulta tu historial de operaciones e inicia sesión antes de reintentar.',
    )
  }
  const digest = await crypto.subtle.digest(
    'SHA-256',
    new TextEncoder().encode(JSON.stringify(payload)),
  )
  const fingerprint = Array.from(new Uint8Array(digest), (byte) =>
    byte.toString(16).padStart(2, '0'),
  ).join('')
  return { slot: `alas-operation:${profile.id}:${type}`, fingerprint }
}
function readPending(slot: string): PendingOperation | null {
  const raw = sessionStorage.getItem(slot)
  if (!raw) return null
  try {
    const value: unknown = JSON.parse(raw)
    if (
      value &&
      typeof value === 'object' &&
      'fingerprint' in value &&
      typeof value.fingerprint === 'string' &&
      'key' in value &&
      typeof value.key === 'string'
    ) {
      return {
        fingerprint: value.fingerprint,
        key: value.key,
        acceptedTotal:
          'acceptedTotal' in value && typeof value.acceptedTotal === 'string'
            ? value.acceptedTotal
            : undefined,
      }
    }
  } catch {
    /* Invalid metadata cannot authorize a retry. */
  }
  throw new OperationPendingError(
    'Consulta tu historial de operaciones antes de enviar otra transacción.',
  )
}
export function definitiveRejection(error: unknown) {
  return (
    error instanceof ApiError &&
    error.status >= 400 &&
    error.status < 500 &&
    !['session_invalidated', 'not_authenticated'].includes(error.code)
  )
}
export function useOperationKey(type: string) {
  const slot = useRef<string | null>(null)
  return {
    forRequest: async (payload: unknown) => {
      const identity = await operationIdentity(type, payload)
      slot.current = identity.slot
      const previous = readPending(identity.slot)
      if (previous && previous.fingerprint !== identity.fingerprint)
        throw new OperationPendingError(
          'Consulta tu historial de operaciones antes de modificar una operación pendiente.',
        )
      const operation = previous || {
        fingerprint: identity.fingerprint,
        key: crypto.randomUUID(),
      }
      sessionStorage.setItem(identity.slot, JSON.stringify(operation))
      return operation.key
    },
    clear: () => {
      if (slot.current) sessionStorage.removeItem(slot.current)
    },
  }
}

export async function pendingPurchaseTotal(input: unknown) {
  const identity = await operationIdentity('purchase', input)
  const stored = readPending(identity.slot)
  if (stored && stored.fingerprint !== identity.fingerprint)
    throw new OperationPendingError(
      'Consulta tu historial de compras antes de modificar una compra pendiente.',
    )
  return stored?.acceptedTotal
}

export function useConfirmedPurchase() {
  const pending = useRef<{
    input: string
    payload: Record<string, unknown>
    key: string
  } | null>(null)
  const locked = useRef(false)
  return async (
    input: Record<string, unknown>,
    quoteInput: Record<string, unknown>,
    confirm?: (info: { total: string; balance: string }) => Promise<boolean>,
  ) => {
    if (locked.current) return null
    locked.current = true
    try {
      const identity = await operationIdentity('purchase', input)
      const fingerprint = identity.fingerprint
      const scopedFingerprint = `${identity.slot}:${fingerprint}`
      const stored = readPending(identity.slot)
      if (stored && stored.fingerprint !== fingerprint)
        throw new OperationPendingError(
          'Consulta tu historial de compras antes de modificar una compra pendiente.',
        )
      if (stored && !stored.acceptedTotal)
        throw new OperationPendingError(
          'Consulta tu historial de compras antes de enviar otra compra.',
        )
      if (stored)
        pending.current = {
          input: scopedFingerprint,
          payload: { ...input, accepted_total: stored.acceptedTotal },
          key: stored.key,
        }
      if (!pending.current || pending.current.input !== scopedFingerprint) {
        const quote = await api.post('/sales/quote/', quoteInput)
        const wallet = await api.get('/sales/wallet/')
        if (Number(wallet.balance) < Number(quote.total)) {
          const total = Number(quote.total)
          const balance = Number(wallet.balance)
          throw new ApiError(400, {
            code: 'insufficient_wallet_balance',
            message: `Saldo insuficiente. Total cotizado: $${total} COP; saldo $${balance} COP.`,
            details: {
              total: String(total),
              balance: String(balance),
              difference: String(total - balance),
            },
          })
        }
        if (confirm) {
          const accepted = await confirm({
            total: String(quote.total),
            balance: String(wallet.balance),
          })
          if (!accepted) return null
        }
        pending.current = {
          input: scopedFingerprint,
          payload: { ...input, accepted_total: quote.total },
          key: crypto.randomUUID(),
        }
        sessionStorage.setItem(
          identity.slot,
          JSON.stringify({
            fingerprint,
            key: pending.current.key,
            acceptedTotal: String(quote.total),
          }),
        )
      }
      try {
        const result = await api.postWithHeaders(
          '/sales/purchases/',
          pending.current.payload,
          { 'Idempotency-Key': pending.current.key },
        )
        pending.current = null
        sessionStorage.removeItem(identity.slot)
        return result
      } catch (error) {
        // A transport/5xx/session-finalization failure may follow a committed purchase.
        // Retrying it must send exactly the previously accepted payload and key, without requoting.
        if (definitiveRejection(error)) {
          pending.current = null
          sessionStorage.removeItem(identity.slot)
        }
        throw error
      }
    } finally {
      locked.current = false
    }
  }
}
