-- Migración: Agregar campos de costos a la tabla recordatorios
-- Fecha: 2026-01-10
-- Descripción: Agrega campos para tracking de costos de mensajes de WhatsApp (Twilio + Meta)

-- Agregar nuevos campos de costos
ALTER TABLE recordatorios
ADD COLUMN IF NOT EXISTS costo_twilio NUMERIC(10, 5) DEFAULT 0.005,
ADD COLUMN IF NOT EXISTS costo_meta NUMERIC(10, 5) DEFAULT 0.0,
ADD COLUMN IF NOT EXISTS costo_total NUMERIC(10, 5) DEFAULT 0.005,
ADD COLUMN IF NOT EXISTS en_ventana_servicio BOOLEAN DEFAULT FALSE;

-- Actualizar registros existentes con costos calculados
-- Los mensajes existentes asumimos que fueron enviados fuera de ventana de servicio

UPDATE recordatorios
SET
  costo_twilio = 0.005,
  costo_meta = CASE
    WHEN tipo IN ('seguimiento', 'cita_24h', 'checkin', 'consulta') THEN 0.0085
    WHEN tipo = 'conversacion' THEN 0.0
    ELSE 0.0085
  END,
  costo_total = 0.005 + CASE
    WHEN tipo IN ('seguimiento', 'cita_24h', 'checkin', 'consulta') THEN 0.0085
    WHEN tipo = 'conversacion' THEN 0.0
    ELSE 0.0085
  END,
  en_ventana_servicio = FALSE
WHERE costo_total IS NULL OR costo_total = 0.005;

-- Crear índice para consultas de estadísticas por fecha
CREATE INDEX IF NOT EXISTS idx_recordatorios_fecha_enviada_estado
ON recordatorios(fecha_enviada, estado)
WHERE estado = 'enviado';

-- Crear índice para consultas por paciente y fecha
CREATE INDEX IF NOT EXISTS idx_recordatorios_paciente_fecha
ON recordatorios(paciente_id, fecha_enviada);

-- Comentarios en las columnas
COMMENT ON COLUMN recordatorios.costo_twilio IS 'Tarifa de Twilio por mensaje (fija en $0.005 USD)';
COMMENT ON COLUMN recordatorios.costo_meta IS 'Tarifa de Meta WhatsApp (variable según tipo de mensaje)';
COMMENT ON COLUMN recordatorios.costo_total IS 'Costo total del mensaje (Twilio + Meta)';
COMMENT ON COLUMN recordatorios.en_ventana_servicio IS 'Si el mensaje fue enviado dentro de la ventana de servicio de 24h (reduce costo)';

-- Verificar resultados
SELECT
  tipo,
  COUNT(*) as total,
  AVG(costo_total) as costo_promedio,
  SUM(costo_total) as costo_total_acumulado
FROM recordatorios
WHERE estado = 'enviado'
GROUP BY tipo;

-- Mostrar un resumen de costos
SELECT
  'Total mensajes' as metrica,
  COUNT(*) as valor
FROM recordatorios
WHERE estado = 'enviado'
UNION ALL
SELECT
  'Costo total USD' as metrica,
  SUM(costo_total)::NUMERIC(10,2) as valor
FROM recordatorios
WHERE estado = 'enviado'
UNION ALL
SELECT
  'Costo promedio por mensaje' as metrica,
  AVG(costo_total)::NUMERIC(10,5) as valor
FROM recordatorios
WHERE estado = 'enviado';
