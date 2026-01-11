export interface User {
  id: string;
  nombre: string;
  email: string;
  created_at: string;
}

export interface Paciente {
  id: string;
  nombre: string;
  telefono: string;
  email?: string;
  fecha_nacimiento?: string;
  objetivo?: string;
  peso_inicial?: number;
  peso_actual?: number;
  peso_meta?: number;
  altura?: number;
  alergias?: string[];
  restricciones_alimentarias?: string[];
  condiciones_medicas?: string[];
  frecuencia_seguimiento?: number;
  recordatorios_activos: boolean;
  activo: boolean;
  created_at: string;
}

export interface Cita {
  id: string;
  paciente_id: string;
  fecha_hora: string;
  duracion_minutos: number;
  tipo: string;
  estado: string;
  notas?: string;
  google_calendar_event_id?: string;
  created_at: string;
}

export interface Conversacion {
  id: string;
  paciente_id: string;
  mensaje: string;
  es_del_paciente: boolean;
  intencion?: string;
  entidades?: any;
  created_at: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  nombre: string;
  email: string;
  password: string;
}
