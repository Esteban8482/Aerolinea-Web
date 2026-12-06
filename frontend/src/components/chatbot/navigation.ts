import type { NavigationAction, Destination } from './types'
export const routes: Record<Destination, string> = {
  flight_search: '/vuelos', destinations: '/catalogo', promotions: '/noticias', checkin: '/check-in', trips: '/mis-viajes', history: '/historial', wallet: '/billetera', recommendations: '/recomendaciones', cancellations: '/cancelaciones', support: '/mensajes', registration: '/registro', login: '/login', profile: '/perfil',
}
const fields = ['origen_id', 'destino_id', 'fecha_salida', 'fecha_regreso', 'tipo_trayecto', 'pasajeros', 'clase'] as const
export function actionPath(action: NavigationAction): string {
  const route = routes[action.destination]
  if (!route) return '/vuelos'
  if (action.destination !== 'flight_search') return route
  const params = new URLSearchParams()
  for (const field of fields) {
    const value = action.parameters[field]
    if (value !== null && value !== undefined) params.set(field, String(value))
  }
  return route + (params.size ? `?${params}` : '')
}
