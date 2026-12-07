import { useCallback, useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, ApiError } from '../api'
import { OperationPendingError, definitiveRejection, useOperationKey } from '../operations'
import { Dialog } from './UI'

interface Method {
  id: number
  tipo: string
  alias: string
  titular: string
  cardholder_first_name: string
  cardholder_last_name: string
  marca: string
  numero_enmascarado: string
  activo: boolean
  disponibilidad: 'DISPONIBLE' | 'VENCIDO' | 'INACTIVO'
  mes_vencimiento: number | null
  anio_vencimiento: number | null
}

interface Movement {
  id: number
  tipo: string
  valor: string
  saldo_resultante: string
  referencia: string
  creado_en: string
  medio_pago?: {
    id: number
    alias: string
    marca: string
    numero_enmascarado: string
  } | null
}

interface WithdrawalChallengeInfo {
  challenge_id: number
  medio_pago_id: number
  destino_enmascarado: string
  monto: string
  expires_at: string
}

export default function WalletPanel({
  onBalance,
  onAddCard,
}: {
  onAddCard?: () => void
  onBalance?: (balance: string) => void
}) {
  const [balance, setBalance] = useState('')
  const [methods, setMethods] = useState<Method[]>([])
  const [movements, setMovements] = useState<Movement[]>([])
  const [next, setNext] = useState<string | null>(null)

  const [mode, setMode] = useState<'DEPOSIT' | 'WITHDRAW'>('DEPOSIT')
  const [selected, setSelected] = useState('')
  const [amount, setAmount] = useState('1000')

  const [withdrawSelected, setWithdrawSelected] = useState('')
  const [withdrawAmount, setWithdrawAmount] = useState('1000')
  const [withdrawCode, setWithdrawCode] = useState('')
  const [challenge, setChallenge] = useState<WithdrawalChallengeInfo | null>(null)
  const [confirmWithdraw, setConfirmWithdraw] = useState(false)

  const transactionLock = useRef(false)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [confirmDeposit, setConfirmDeposit] = useState(false)
  const [removeMethod, setRemoveMethod] = useState<Method | null>(null)

  const depositKey = useOperationKey('deposit')
  const withdrawKey = useOperationKey('withdraw')

  const load = useCallback(async () => {
    const [wallet, firstMethods, history] = await Promise.all([
      api.get('/sales/wallet/'),
      api.get('/sales/wallet/payment-methods/'),
      api.get('/sales/wallet/movements/'),
    ])
    const all = [...firstMethods.results]
    let page = firstMethods.next
    while (page) {
      const url = new URL(page, location.origin)
      const data = await api.get(url.pathname.replace('/api/v1', '') + url.search)
      all.push(...data.results)
      page = data.next
    }
    setBalance(wallet.balance)
    setMethods(all)
    setMovements(history.results)
    setNext(history.next)
    onBalance?.(wallet.balance)
  }, [onBalance])

  useEffect(() => {
    load().catch(() => setNotice('No se pudo cargar la billetera.'))
  }, [load])

  const errorText = (error: unknown) =>
    error instanceof ApiError
      ? `${error.message} ${Object.values(error.details).flat().join(' ')}`.trim()
      : error instanceof OperationPendingError ? error.message : 'No se confirmó el resultado. Puedes reintentar la misma operación.'

  function formatMethodLabel(method?: Method | null): string {
    if (!method) return 'No seleccionado'
    if (method.marca) {
      const brand =
        method.marca === 'MASTERCARD'
          ? 'Mastercard'
          : method.marca === 'VISA'
            ? 'Visa'
            : 'Tarjeta'
      return `${brand} ${method.numero_enmascarado}`
    }
    return `${method.alias || 'Cuenta'} (${method.numero_enmascarado})`
  }

  async function deposit() {
    if (transactionLock.current || !selected) return
    transactionLock.current = true
    const payload = { monto: amount, medio_pago_id: Number(selected) }
    setBusy(true)
    setNotice('')
    try {
      await api.postWithHeaders('/sales/wallet/deposit/', payload, {
        'Idempotency-Key': await depositKey.forRequest(payload),
      })
      depositKey.clear()
      setNotice('Depósito confirmado.')
      try {
        await load()
      } catch {
        setNotice(
          'Depósito confirmado. No fue posible actualizar el saldo visible; recarga la consulta antes de otra operación.'
        )
      }
    } catch (e) {
      if (definitiveRejection(e)) depositKey.clear()
      setNotice(errorText(e))
    } finally {
      transactionLock.current = false
      setBusy(false)
      setConfirmDeposit(false)
    }
  }

  async function requestWithdrawalCode() {
    if (!withdrawSelected) return
    const numVal = Number(withdrawAmount)
    const numBal = Number(balance || '0')
    if (!Number.isFinite(numVal) || numVal < 1000) {
      setNotice('El monto mínimo de retiro es $1.000 COP.')
      return
    }
    if (numVal > numBal) {
      setNotice('El monto solicitado excede el saldo disponible en tu billetera.')
      return
    }
    setBusy(true)
    setNotice('')
    try {
      const data = await api.post('/sales/wallet/withdraw/challenge/', {
        medio_pago_id: Number(withdrawSelected),
        monto: withdrawAmount,
      })
      setChallenge(data)
      setWithdrawCode('')
      withdrawKey.clear()
      setNotice(
        `Enviamos un código de verificación de 6 dígitos a tu correo para autorizar el retiro hacia ${data.destino_enmascarado}.`
      )
    } catch (e) {
      setNotice(errorText(e))
    } finally {
      transactionLock.current = false
      setBusy(false)
    }
  }

  async function executeWithdrawal() {
    if (transactionLock.current || !challenge) return
    transactionLock.current = true
    const payload = {
      challenge_id: challenge.challenge_id,
      medio_pago_id: challenge.medio_pago_id,
      monto: challenge.monto,
      codigo: withdrawCode.trim(),
    }
    setBusy(true)
    setNotice('')
    try {
      await api.postWithHeaders('/sales/wallet/withdraw/', payload, {
        'Idempotency-Key': await withdrawKey.forRequest(payload),
      })
      withdrawKey.clear()
      setChallenge(null)
      setWithdrawCode('')
      setNotice('Retiro ejecutado exitosamente.')
      try {
        await load()
      } catch {
        setNotice(
          'Retiro confirmado. Recarga la página para ver el saldo actualizado.'
        )
      }
    } catch (e) {
      if (definitiveRejection(e)) withdrawKey.clear()
      setNotice(errorText(e))
    } finally {
      transactionLock.current = false
      setBusy(false)
      setConfirmWithdraw(false)
    }
  }

  async function remove(method: Method) {
    setBusy(true)
    try {
      await api.delete(`/sales/wallet/payment-methods/${method.id}/`)
      setNotice('Método de pago eliminado.')
      setRemoveMethod(null)
      await load()
    } catch (e) {
      setNotice(errorText(e))
    } finally {
      transactionLock.current = false
      setBusy(false)
    }
  }

  async function more() {
    if (!next) return
    try {
      const url = new URL(next, location.origin)
      const data = await api.get(url.pathname.replace('/api/v1', '') + url.search)
      setMovements([...movements, ...data.results])
      setNext(data.next)
    } catch (e) {
      setNotice(errorText(e))
    }
  }

  const eligibleMethods = methods.filter(
    (method) => method.activo && method.disponibilidad === 'DISPONIBLE'
  )
  const numericBalance = Number(balance || '0')
  const withdrawExceedsBalance = Number(withdrawAmount) > numericBalance

  return (
    <section className="wallet-panel form-container" aria-label="Billetera">
      <header className="wallet-panel__header">
        <div>
          <h2>Billetera</h2>
        </div>
        <p className="wallet-panel__balance">
          Saldo disponible <strong>${balance || '…'} COP</strong>
        </p>
      </header>
      {notice && (
        <p role="status" className="alert">
          {notice}
        </p>
      )}

      <div className="wallet-panel__section">
        <h3>Métodos de pago registrados</h3>
        {!methods.length && (
          <div className="empty-state">
            <strong>Aún no tienes métodos de pago.</strong>
            <p>Añade tu primer método para depositar o retirar dinero de tu billetera.</p>
            {onAddCard ? (
              <button className="btn btn--primary" onClick={onAddCard}>
                Añadir tarjeta
              </button>
            ) : (
              <Link className="btn btn--primary" to="/metodos/nueva">
                Añadir tarjeta
              </Link>
            )}
          </div>
        )}
        <div className="wallet-panel__methods">
          {methods.map((method) => (
            <div className="wallet-panel__method" key={method.id}>
              <div>
                <strong>{formatMethodLabel(method)}</strong>
                <div>
                  {method.cardholder_first_name || method.cardholder_last_name
                    ? `${method.cardholder_first_name} ${method.cardholder_last_name}`
                    : method.titular}
                  {method.mes_vencimiento &&
                    ` · Vence ${String(method.mes_vencimiento).padStart(2, '0')}/${String(method.anio_vencimiento).slice(-2)}`}
                </div>
                <span
                  className={`tag tag--${method.disponibilidad === 'DISPONIBLE' ? 'success' : 'warning'}`}
                >
                  {method.disponibilidad === 'DISPONIBLE'
                    ? 'Disponible'
                    : method.disponibilidad === 'VENCIDO'
                      ? 'Vencido'
                      : 'Inactivo'}
                </span>
              </div>
              {method.activo && (
                <div className="wallet-panel__actions">
                  <button
                    type="button"
                    className="btn btn--secondary btn--small"
                    disabled={busy}
                    onClick={() => setRemoveMethod(method)}
                  >
                    Eliminar método de pago
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
        {methods.length > 0 && (
          <Link
            onClick={(event) => {
              if (onAddCard) {
                event.preventDefault()
                onAddCard()
              }
            }}
            className="btn btn--secondary"
            to="/metodos/nueva"
            style={{ marginTop: '0.75rem' }}
          >
            Añadir otra tarjeta
          </Link>
        )}
      </div>

      <div className="wallet-panel__section">
        <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem', flexWrap: 'wrap' }} role="tablist" aria-label="Operaciones de billetera">
          <button
            type="button"
            role="tab"
            aria-selected={mode === 'DEPOSIT'}
            className={`btn ${mode === 'DEPOSIT' ? 'btn--primary' : 'btn--secondary'} btn--small`}
            onClick={() => setMode('DEPOSIT')}
          >
            Depositar dinero
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={mode === 'WITHDRAW'}
            className={`btn ${mode === 'WITHDRAW' ? 'btn--primary' : 'btn--secondary'} btn--small`}
            onClick={() => setMode('WITHDRAW')}
          >
            Retirar dinero (2FA)
          </button>
        </div>

        {mode === 'DEPOSIT' ? (
          <div>
            <h3>Añadir dinero</h3>
            <div className="wallet-panel__deposit-form">
              <label className="form-group">
                Desde método registrado
                <select
                  className="form-select"
                  value={selected}
                  onChange={(event) => setSelected(event.target.value)}
                >
                  <option value="">Selecciona un método</option>
                  {eligibleMethods.map((method) => (
                    <option key={method.id} value={method.id}>
                      {formatMethodLabel(method)}
                    </option>
                  ))}
                </select>
              </label>
              <label className="form-group">
                Monto COP
                <input
                  className="form-input"
                  type="number"
                  min="1000"
                  step="0.01"
                  value={amount}
                  onChange={(event) => setAmount(event.target.value)}
                />
              </label>
              <button
                type="button"
                className="btn btn--primary"
                disabled={busy || !selected || Number(amount) < 1000}
                onClick={() => setConfirmDeposit(true)}
              >
                Confirmar depósito
              </button>
            </div>
          </div>
        ) : (
          <div>
            <h3>Retirar fondos hacia un medio registrado</h3>
            <p className="form-hint" style={{ marginBottom: '0.75rem' }}>
              Por seguridad, todo retiro requiere validar un código de segundo factor enviado a tu correo electrónico.
            </p>
            {!challenge ? (
              <div className="wallet-panel__deposit-form">
                <label className="form-group">
                  Hacia método registrado
                  <select
                    className="form-select"
                    value={withdrawSelected}
                    onChange={(event) => setWithdrawSelected(event.target.value)}
                  >
                    <option value="">Selecciona destino del retiro</option>
                    {eligibleMethods.map((method) => (
                      <option key={method.id} value={method.id}>
                        {formatMethodLabel(method)}
                      </option>
                    ))}
                  </select>
                </label>
                <label className="form-group">
                  Monto a retirar (COP)
                  <input
                    className="form-input"
                    type="number"
                    min="1000"
                    step="0.01"
                    value={withdrawAmount}
                    onChange={(event) => setWithdrawAmount(event.target.value)}
                  />
                  {withdrawExceedsBalance && (
                    <span className="form-error" role="alert">
                      El monto solicitado supera tu saldo disponible (${balance} COP).
                    </span>
                  )}
                </label>
                <button
                  type="button"
                  className="btn btn--primary"
                  disabled={
                    busy ||
                    !withdrawSelected ||
                    Number(withdrawAmount) < 1000 ||
                    withdrawExceedsBalance
                  }
                  onClick={requestWithdrawalCode}
                >
                  {busy ? 'Enviando código…' : 'Solicitar código de segundo factor'}
                </button>
              </div>
            ) : (
              <div className="wallet-panel__deposit-form">
                <div className="movement-summary">
                  <span>Retiro pendiente de confirmación</span>
                  <strong>
                    ${challenge.monto} COP → {challenge.destino_enmascarado}
                  </strong>
                </div>
                <label className="form-group">
                  Código de segundo factor (6 dígitos)
                  <input
                    className="form-input"
                    type="text"
                    inputMode="numeric"
                    maxLength={6}
                    placeholder="000000"
                    value={withdrawCode}
                    onChange={(event) =>
                      setWithdrawCode(event.target.value.replace(/\D/g, '').slice(0, 6))
                    }
                  />
                  <span className="form-hint">
                    Vigente hasta {new Date(challenge.expires_at).toLocaleTimeString('es-CO')}.
                  </span>
                </label>
                <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                  <button
                    type="button"
                    className="btn btn--primary"
                    disabled={busy || withdrawCode.length !== 6}
                    onClick={() => setConfirmWithdraw(true)}
                  >
                    Ejecutar retiro
                  </button>
                  <button
                    type="button"
                    className="btn btn--secondary"
                    disabled={busy}
                    onClick={() => {
                      setChallenge(null)
                      setWithdrawCode('')
                    }}
                  >
                    Cambiar monto o destino
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="wallet-panel__section">
        <h3>Actividad reciente</h3>
        {!movements.length && <p>No hay movimientos.</p>}
        <ul className="wallet-panel__movements">
          {movements.map((movement) => {
            const descriptions: Record<string, string> = {
              DEPOSITO: 'Dinero añadido',
              COMPRA: 'Compra de tiquetes',
              REEMBOLSO: 'Reembolso',
              RETIRO: 'Retiro de fondos',
            }
            const date = new Date(movement.creado_en).toLocaleString('es-CO', {
              dateStyle: 'medium',
              timeStyle: 'short',
            })
            const formattedVal = new Intl.NumberFormat('es-CO', {
              style: 'currency',
              currency: 'COP',
              maximumFractionDigits: 2,
            }).format(Number(movement.valor))
            const formattedAfter = new Intl.NumberFormat('es-CO', {
              style: 'currency',
              currency: 'COP',
              maximumFractionDigits: 2,
            }).format(Number(movement.saldo_resultante))
            const methodLabel = movement.medio_pago?.numero_enmascarado
              ? ` · ${movement.medio_pago.numero_enmascarado}`
              : ''
            return (
              <li key={movement.id}>
                <strong>{descriptions[movement.tipo] ?? movement.tipo}</strong>
                <span>
                  {' '}
                  · {date}
                  {methodLabel} · {movement.referencia}
                </span>
                <strong
                  className={
                    movement.tipo === 'COMPRA' || movement.tipo === 'RETIRO'
                      ? ''
                      : 'movement-positive'
                  }
                >
                  {' '}
                  · {movement.tipo === 'COMPRA' || movement.tipo === 'RETIRO' ? '−' : '+'}
                  {formattedVal}
                </strong>
                <span style={{ color: 'var(--color-text-secondary)', fontSize: '0.85rem' }}>
                  {' '}
                  (Saldo: {formattedAfter})
                </span>
              </li>
            )
          })}
        </ul>
        {next && (
          <button
            type="button"
            className="btn btn--secondary btn--small"
            disabled={busy}
            onClick={more}
          >
            Más movimientos
          </button>
        )}
      </div>

      {confirmDeposit && (
        <Dialog
          title="Confirmar depósito"
          onClose={() => setConfirmDeposit(false)}
          closeDisabled={busy}
        >
          <p>Revisa el importe y el método antes de confirmar.</p>
          <div className="movement-summary">
            <span>Importe</span>
            <strong>
              {new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP' }).format(
                Number(amount)
              )}
            </strong>
          </div>
          <div className="movement-summary">
            <span>Método de pago</span>
            <strong>
              {formatMethodLabel(methods.find((item) => item.id === Number(selected)))}
            </strong>
          </div>
          <div className="form-actions">
            <button type="button" className="btn btn--primary" disabled={busy} onClick={deposit}>
              {busy ? 'Confirmando…' : 'Confirmar depósito'}
            </button>
            <button
              type="button"
              className="btn btn--secondary"
              disabled={busy}
              onClick={() => setConfirmDeposit(false)}
            >
              Volver
            </button>
          </div>
        </Dialog>
      )}

      {confirmWithdraw && challenge && (
        <Dialog
          title="Confirmar retiro de billetera"
          onClose={() => setConfirmWithdraw(false)}
          closeDisabled={busy}
        >
          <p>Se descontará el monto de tu billetera tras validar el código de segundo factor.</p>
          <div className="movement-summary">
            <span>Monto a retirar</span>
            <strong>
              {new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP' }).format(
                Number(challenge.monto)
              )}
            </strong>
          </div>
          <div className="movement-summary">
            <span>Destino</span>
            <strong>{challenge.destino_enmascarado}</strong>
          </div>
          <div className="form-actions">
            <button
              type="button"
              className="btn btn--primary"
              disabled={busy}
              onClick={executeWithdrawal}
            >
              {busy ? 'Procesando retiro…' : 'Confirmar retiro'}
            </button>
            <button
              type="button"
              className="btn btn--secondary"
              disabled={busy}
              onClick={() => setConfirmWithdraw(false)}
            >
              Volver
            </button>
          </div>
        </Dialog>
      )}

      {removeMethod && (
        <Dialog
          title="Eliminar método de pago"
          onClose={() => setRemoveMethod(null)}
          closeDisabled={busy}
        >
          <p>El método dejará de estar disponible. Los movimientos históricos se conservarán.</p>
          <div className="form-actions">
            <button
              type="button"
              className="btn btn--danger"
              disabled={busy}
              onClick={() => remove(removeMethod)}
            >
              {busy ? 'Eliminando…' : 'Eliminar método de pago'}
            </button>
            <button
              type="button"
              className="btn btn--secondary"
              disabled={busy}
              onClick={() => setRemoveMethod(null)}
            >
              Cancelar
            </button>
          </div>
        </Dialog>
      )}
    </section>
  )
}
