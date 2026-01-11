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

export interface Consulta {
  id: string;
  paciente_id: string;
  fecha: string;
  peso?: number;
  imc?: number;
  grasa_corporal?: number;
  masa_muscular?: number;
  medidas?: {
    cintura?: number;
    cadera?: number;
    brazo_derecho?: number;
    brazo_izquierdo?: number;
    pierna_derecha?: number;
    pierna_izquierda?: number;
    pecho?: number;
  };
  notas_nutriologo?: string;
  ajustes_plan?: string;
  adherencia_plan?: number;
  dificultades_reportadas?: string;
  proxima_cita_sugerida?: string;
  google_calendar_event_id?: string;
  created_at: string;
}

export interface Progreso {
  paciente_id: string;
  total_consultas: number;
  primera_consulta?: string;
  ultima_consulta?: string;
  peso_inicial?: number;
  peso_actual?: number;
  peso_meta?: number;
  peso_perdido?: number;
  porcentaje_progreso?: number;
  historial_peso: Array<{
    fecha: string;
    peso: number;
    imc?: number;
  }>;
  imc_inicial?: number;
  imc_actual?: number;
  adherencia_promedio?: number;
}
