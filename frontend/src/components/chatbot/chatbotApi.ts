import { api } from '../../api'
import { destinations, type ChatResponse } from './types'
const fields = ['origen_id', 'destino_id', 'fecha_salida', 'fecha_regreso', 'tipo_trayecto', 'pasajeros', 'clase']
function validCriteria(value: unknown, partial = false): boolean {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return false
  const record = value as Record<string, unknown>
  if (Object.keys(record).some(key => !fields.includes(key))) return false
  if (!partial && fields.some(key => !(key in record))) return false
  return Object.entries(record).every(([key, entry]) => {
    if (entry === null) return true
    if (key === 'origen_id' || key === 'destino_id') return Number.isSafeInteger(entry) && Number(entry) > 0
    if (key === 'pasajeros') return Number.isInteger(entry) && Number(entry) >= 1 && Number(entry) <= 5
    if (key === 'tipo_trayecto') return entry === 'UNICO' || entry === 'COMPLETO'
    if (key === 'clase') return entry === 'ECONOMICA' || entry === 'PRIMERA_CLASE'
    return typeof entry === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(entry)
  })
}
function validate(value: unknown): ChatResponse {
  if (!value || typeof value !== 'object') throw new Error('Respuesta no válida')
  const data = value as ChatResponse
  if (typeof data.message !== 'string' || data.message.length > 3000 || typeof data.intent !== 'string' || !['collecting', 'clarification', 'ready', 'guidance', 'unknown'].includes(data.status) || !validCriteria(data.criteria) || !Array.isArray(data.suggestions) || data.suggestions.length > 8 || data.suggestions.some(s => !s || typeof s.label !== 'string' || s.label.length > 100 || typeof s.selection_id !== 'string' || s.selection_id.length > 64)) throw new Error('Respuesta no válida')
  if (data.action !== null && (!data.action || data.action.type !== 'navigate' || !destinations.includes(data.action.destination) || typeof data.action.label !== 'string' || data.action.label.length > 100 || !validCriteria(data.action.parameters, true))) throw new Error('Acción no válida')
  return data
}
// Uses the shared cookie/CSRF transport. Deadline failures leave conventional navigation usable.
async function bounded(call: Promise<unknown>): Promise<ChatResponse> {
  let timer: ReturnType<typeof setTimeout> | undefined
  try {
    return validate(await Promise.race([call, new Promise<never>((_, reject) => { timer = setTimeout(() => reject(new Error('Tiempo de espera agotado')), 15000) })]))
  } finally { clearTimeout(timer) }
}
export const chatbotApi = {
  options: () => bounded(api.get('/chatbot/options/')),
  message: (body: { message: string } | { selection_id: string }) => bounded(api.post('/chatbot/message/', body)),
  reset: () => bounded(api.post('/chatbot/reset/', {})),
}
