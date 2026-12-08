export interface Ciudad {
  id: number
  nombre: string
  codigo_pais: string
  zona_horaria: string
  es_capital_principal: boolean
  origen_internacional: boolean
  destino_internacional: boolean
  imagen_url: string
}

export interface Ruta {
  id: number
  origen: Ciudad
  destino: Ciudad
  tipo_vuelo: 'NACIONAL' | 'INTERNACIONAL'
  duracion_min: number
  activa: boolean
}

export interface Vuelo {
  id: number
  codigo_vuelo: string
  currency: string
  tipo_vuelo: 'NACIONAL' | 'INTERNACIONAL'
  origen_id: number
  destino_id: number
  origen: string
  destino: string
  imagen_url: string
  fecha_salida: string
  hora_salida: string
  salida_utc: string
  tiempo_vuelo_min: number
  fecha_llegada: string
  hora_llegada: string
  llegada_utc: string
  precio_vigente_economica: string
  precio_vigente_primera: string
  costo_persona_economica: string
  costo_persona_primera: string
  capacidad_total: number
  cupos_disponibles_primera: number
  cupos_disponibles_economica: number
  estado: 'PROGRAMADO' | 'REALIZADO' | 'CANCELADO'
  clase_aplicable: 'ECONOMICA' | 'PRIMERA_CLASE' | ''
  precio_por_persona: string
  precio_original: string
  tiene_promocion: boolean
  asientos_disponibles: number
}

export interface VueloDetalle extends Omit<Vuelo, 'origen' | 'destino' | 'origen_id' | 'destino_id' | 'clase_aplicable' | 'precio_por_persona' | 'precio_original' | 'tiene_promocion' | 'asientos_disponibles'> {
  ruta: Ruta
  cupos_primera_clase: number
  cupos_economica: number
  motivo_cancelacion: string
  cancelado_en: string | null
  creado_por: number
  creado_en: string
  actualizado_en: string
}

export interface Silla {
  id: number
  numero_silla: number
  codigo_silla: string
  clase: 'PRIMERA_CLASE' | 'ECONOMICA'
  estado: 'DISPONIBLE' | 'RESERVADA' | 'OCUPADA'
  espacio_extra: boolean
}

export interface Viajero {
  id?: number
  documento: string
  tipo_documento?: string
  nombres: string
  apellidos: string
  fecha_nacimiento: string
  genero?: string
  telefono?: string
  correo: string
  nombre_contacto?: string
  telefono_contacto?: string
}

export interface Reserva {
  id: number
  vuelo: Vuelo
  vuelo_regreso?: Vuelo | null
  tipo_trayecto: 'UNICO' | 'COMPLETO'
  clase: 'PRIMERA_CLASE' | 'ECONOMICA'
  limite_vigencia: string
  estado: 'VIGENTE' | 'COMPRADA' | 'VENCIDA' | 'CANCELADA'
  creada_en: string
  viajeros: Viajero[]
}

export interface Tiquete {
  purchase_id: number
  locator: string
  id: number
  codigo_tiquete: string
  vuelo: Vuelo
  viajero: Viajero
  silla: Silla
  clase: 'PRIMERA_CLASE' | 'ECONOMICA'
  precio_pagado: string
  numero_cambios_silla: number
  estado_checkin: 'PENDIENTE' | 'CONFIRMADO'
  fecha_checkin?: string | null
  estado: 'ACTIVO' | 'CANCELADO' | 'PENDIENTE_RESOLUCION'
  can_checkin?: boolean
  can_change_seat?: boolean
  can_download_boarding_pass?: boolean
}

export interface Compra {
  id: number
  localizador: string
  pending_resolutions: number[]
  disrupted: boolean
  valor_pagado: string
  tipo_trayecto: 'UNICO' | 'COMPLETO'
  estado: 'CONFIRMADA' | 'CANCELADA'
  fecha_compra: string
  fecha_cancelacion?: string | null
  tiquetes: Tiquete[]
}

export interface PerfilUsuario {
  id: number
  username: string
  email: string | null
  first_name: string
  last_name: string
  document_number: string
  document_type: string
  birth_date: string | null
  birth_place: string
  birth_city_id?: number | null
  phone: string
  gender: string
  role: string
  is_email_verified: boolean
  wallet_balance: string | null
  news_subscribed?: boolean
  suscrito_noticias_en?: string | null
  has_profile_image?: boolean
  profile_complete?: boolean
}

export interface HistoryOperation {
  operation_type: 'COMPRA' | 'RESERVA'
  id: number
  fecha_operacion: string
  estado: string
  localizador: string
  tipo_trayecto: 'UNICO' | 'COMPLETO'
  clase: 'PRIMERA_CLASE' | 'ECONOMICA' | ''
  valor_total: string
  currency: string
  limite_vigencia: string | null
  fecha_cancelacion: string | null
  disrupted: boolean
  pending_resolutions: number[]
  can_purchase: boolean
  can_cancel: boolean
  can_checkin: boolean
  vuelos: Vuelo[]
  viajeros: Viajero[]
  tiquetes: Tiquete[]
}

export interface FlightSearchResult {
  tipo_trayecto: 'UNICO' | 'COMPLETO'
  pasajeros: number
  clase: string
  vuelos_ida: Vuelo[]
  vuelos_regreso: Vuelo[]
}



export type CheckInTicket = Omit<Tiquete, 'precio_pagado'>
