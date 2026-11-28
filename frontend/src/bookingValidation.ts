import type { ViajeroFormData } from './components/BookingModal'
export type TravellerErrors = Record<string, string>
export const fieldLabels: Record<keyof ViajeroFormData, string> = {
  documento: 'Número de documento', tipo_documento: 'Tipo de documento', nombres: 'Nombres',
  apellidos: 'Apellidos', fecha_nacimiento: 'Fecha de nacimiento', genero: 'Género',
  telefono: 'Teléfono del viajero', correo: 'Correo electrónico',
  nombre_contacto: 'Nombre completo del contacto', telefono_contacto: 'Teléfono del contacto',
}
// Longitudes de ViajeroInputSerializer (EmailField: longitud persistida en Viajero).
export const fieldLimits: Partial<Record<keyof ViajeroFormData, number>> = {
  documento: 30, tipo_documento: 20, nombres: 80, apellidos: 80, genero: 20,
  telefono: 30, correo: 254, nombre_contacto: 100, telefono_contacto: 30,
}
export function validateTravellers(travellers: ViajeroFormData[], catalogues: Record<string, string[]>, today = new Date().toISOString().slice(0, 10)) {
  const errors: TravellerErrors = {}
  travellers.forEach((traveller, index) => {
    for (const field of Object.keys(fieldLabels) as (keyof ViajeroFormData)[]) {
      const value = traveller[field].trim(), key = `${index}.${field}`
      if (!value) errors[key] = 'Este campo es obligatorio.'
      else if (fieldLimits[field] && [...value].length > fieldLimits[field]!) errors[key] = `Usa máximo ${fieldLimits[field]} caracteres.`
      else if (value.includes('\0')) errors[key] = 'Contiene caracteres no válidos.'
      else if (field === 'correo' && !validEmail(value)) errors[key] = 'Introduce un correo electrónico válido.'
      else if (field === 'fecha_nacimiento') {
        const date = new Date(`${value}T12:00:00Z`)
        if (!/^\d{4}-\d{2}-\d{2}$/.test(value) || !Number(value.slice(0, 4)) || !Number.isFinite(date.getTime()) || date.toISOString().slice(0, 10) !== value) errors[key] = 'Introduce una fecha válida.'
        else if (value > today) errors[key] = 'La fecha de nacimiento no puede estar en el futuro.'
      } else if (field === 'tipo_documento' || field === 'genero') {
        const category = field === 'genero' ? 'gender' : 'document_type'
        if (!catalogues[category]?.includes(value)) errors[key] = 'Selecciona una opción válida del catálogo cargado.'
      }
    }
  })
  return errors
}
function validEmail(value: string) {
  const at = value.lastIndexOf('@')
  if (at < 1) return false
  const local = value.slice(0, at), domain = value.slice(at + 1)
  const localValid = /^[a-z0-9!#$%&'*+/=?^_`{}|~.-]+$/i.test(local) && !local.startsWith('.') && !local.endsWith('.') && !local.includes('..') || /^"(?:[^"\\\r\n]|\\[^\r\n])*"$/.test(local)
  if (!localValid) return false
  if (domain === 'localhost') return true
  try {
    const ascii = new URL(`http://${domain}`).hostname
    return !/[\s/@:#?%\\]/.test(domain) && ascii.split('.').length > 1 && ascii.split('.').every(label => /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/i.test(label)) && /^[a-z-]{2,63}$/i.test(ascii.split('.').at(-1)!)
  } catch { return false }
}
export function bookingErrors(details: unknown) {
  const fields: TravellerErrors = {}, messages: string[] = []
  function walk(value: unknown, path: string[] = []) {
    if (typeof value === 'string') {
      const passenger = path[0] === 'viajeros' && /^\d+$/.test(path[1] ?? '') ? Number(path[1]) : null
      const field = path.find(part => part in fieldLabels) as keyof ViajeroFormData | undefined
      const prefix = [passenger !== null ? `Pasajero #${passenger + 1}` : '', field ? fieldLabels[field] : ''].filter(Boolean).join(' · ')
      messages.push(prefix ? `${prefix}: ${value}` : value)
      if (passenger !== null && field) { const key = `${passenger}.${field}`; fields[key] = [fields[key], value].filter(Boolean).join(' ') }
    } else if (Array.isArray(value)) value.forEach((item, index) => walk(item, typeof item === 'string' ? path : [...path, String(index)]))
    else if (value && typeof value === 'object') Object.entries(value).forEach(([key, item]) => walk(item, [...path, key]))
  }
  walk(details)
  return { fields, messages }
}
