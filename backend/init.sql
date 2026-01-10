-- Habilitar extensión para UUID
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Tabla de usuarios del sistema (nutriólogos)
CREATE TABLE IF NOT EXISTS usuarios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,

    -- Configuración personal
    google_calendar_credentials JSONB,
    twilio_phone_number VARCHAR(20),

    -- Horarios de trabajo
    horarios_trabajo JSONB,

    created_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de pacientes
CREATE TABLE IF NOT EXISTS pacientes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    nombre VARCHAR(100) NOT NULL,
    telefono VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(100),
    fecha_nacimiento DATE,
    fecha_primera_consulta TIMESTAMP,
    fecha_ultima_consulta TIMESTAMP,

    -- Información clínica
    objetivo TEXT,
    peso_inicial DECIMAL(5,2),
    peso_actual DECIMAL(5,2),
    peso_meta DECIMAL(5,2),
    altura DECIMAL(3,2),

    -- Restricciones y alergias
    alergias TEXT[],
    restricciones_alimentarias TEXT[],
    condiciones_medicas TEXT[],

    -- Plan actual
    plan_alimenticio_id UUID,
    notas_generales TEXT,

    -- Configuración de recordatorios
    frecuencia_seguimiento INTEGER DEFAULT 15,
    recordatorios_activos BOOLEAN DEFAULT true,

    -- Metadata
    activo BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de consultas
CREATE TABLE IF NOT EXISTS consultas (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    paciente_id UUID REFERENCES pacientes(id) ON DELETE CASCADE,
    fecha TIMESTAMP NOT NULL,

    -- Mediciones
    peso DECIMAL(5,2),
    imc DECIMAL(4,2),
    grasa_corporal DECIMAL(4,2),
    masa_muscular DECIMAL(4,2),
    medidas JSONB,

    -- Notas de consulta
    notas_nutriologo TEXT,
    ajustes_plan TEXT,

    -- Seguimiento
    adherencia_plan INTEGER,
    dificultades_reportadas TEXT,

    -- Próxima cita
    proxima_cita_sugerida DATE,

    -- Integración Google Calendar
    google_calendar_event_id VARCHAR(255),

    created_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de citas
CREATE TABLE IF NOT EXISTS citas (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    paciente_id UUID REFERENCES pacientes(id) ON DELETE CASCADE,

    fecha_hora TIMESTAMP NOT NULL,
    duracion_minutos INTEGER DEFAULT 60,

    tipo VARCHAR(50) DEFAULT 'seguimiento',
    estado VARCHAR(20) DEFAULT 'confirmada',

    -- Integración Google Calendar
    google_calendar_event_id VARCHAR(255) UNIQUE,
    google_calendar_link TEXT,

    -- Recordatorios de la cita
    recordatorio_enviado BOOLEAN DEFAULT false,
    recordatorio_24h_enviado BOOLEAN DEFAULT false,

    notas TEXT,

    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de recordatorios
CREATE TABLE IF NOT EXISTS recordatorios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    paciente_id UUID REFERENCES pacientes(id) ON DELETE CASCADE,

    tipo VARCHAR(50) NOT NULL,

    -- Programación
    fecha_programada TIMESTAMP NOT NULL,
    fecha_enviada TIMESTAMP,

    -- Contenido
    mensaje TEXT NOT NULL,
    mensaje_generado_por_ia BOOLEAN DEFAULT true,

    -- Respuesta del paciente
    respuesta_paciente TEXT,
    fecha_respuesta TIMESTAMP,

    -- Estado
    estado VARCHAR(20) DEFAULT 'pendiente',

    -- IDs externos
    twilio_message_sid VARCHAR(100),

    created_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de configuración de seguimientos
CREATE TABLE IF NOT EXISTS configuracion_seguimientos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    paciente_id UUID REFERENCES pacientes(id) ON DELETE CASCADE,

    tipo VARCHAR(50) NOT NULL,
    activo BOOLEAN DEFAULT true,
    frecuencia_dias INTEGER,

    -- Horarios permitidos
    hora_inicio TIME DEFAULT '09:00',
    hora_fin TIME DEFAULT '20:00',
    dias_semana INTEGER[],

    ultima_ejecucion TIMESTAMP,
    proxima_ejecucion TIMESTAMP,

    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de conversaciones
CREATE TABLE IF NOT EXISTS conversaciones (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    paciente_id UUID REFERENCES pacientes(id) ON DELETE CASCADE,

    telefono VARCHAR(20) NOT NULL,
    mensaje TEXT NOT NULL,
    es_del_paciente BOOLEAN NOT NULL,

    -- Análisis de IA
    intencion VARCHAR(50),
    entidades JSONB,

    -- Metadata
    twilio_message_sid VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de templates de mensajes
CREATE TABLE IF NOT EXISTS templates_mensajes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

    tipo VARCHAR(50) NOT NULL,
    nombre VARCHAR(100) NOT NULL,

    prompt_base TEXT NOT NULL,
    ejemplo_mensaje TEXT,

    variables TEXT[],

    activo BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Índices para optimización
CREATE INDEX IF NOT EXISTS idx_pacientes_telefono ON pacientes(telefono);
CREATE INDEX IF NOT EXISTS idx_recordatorios_fecha ON recordatorios(fecha_programada, estado);
CREATE INDEX IF NOT EXISTS idx_citas_fecha ON citas(fecha_hora);
CREATE INDEX IF NOT EXISTS idx_conversaciones_paciente ON conversaciones(paciente_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_consultas_paciente ON consultas(paciente_id, fecha DESC);
CREATE INDEX IF NOT EXISTS idx_pacientes_activos ON pacientes(activo) WHERE activo = true;
CREATE INDEX IF NOT EXISTS idx_citas_estado ON citas(estado);

-- Trigger para actualizar updated_at automáticamente
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_pacientes_updated_at BEFORE UPDATE ON pacientes
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_citas_updated_at BEFORE UPDATE ON citas
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_config_seguimientos_updated_at BEFORE UPDATE ON configuracion_seguimientos
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
