export const destinations = ['flight_search', 'destinations', 'promotions', 'checkin', 'trips', 'history', 'wallet', 'recommendations', 'cancellations', 'support', 'registration', 'login', 'profile'] as const
export type Destination = typeof destinations[number]
export interface Criteria {
  origen_id: number | null
  destino_id: number | null
  fecha_salida: string | null
  fecha_regreso: string | null
  tipo_trayecto: 'UNICO' | 'COMPLETO' | null
  pasajeros: number | null
  clase: 'ECONOMICA' | 'PRIMERA_CLASE' | null
}
export interface NavigationAction { type: 'navigate'; destination: Destination; label: string; parameters: Partial<Criteria> }
export interface Suggestion { label: string; selection_id: string }
export interface ChatResponse {
  message: string
  intent: string
  status: 'collecting' | 'clarification' | 'ready' | 'guidance' | 'unknown'
  criteria: Criteria
  suggestions: Suggestion[]
  action: NavigationAction | null
}
export interface Message { id: number; role: 'assistant' | 'user'; text: string; response?: ChatResponse }
