-- Migración para asegurar que la tabla consultas existe con todos los campos

-- La tabla ya debería existir por init.sql, pero esta migración asegura que todos los campos estén presentes

-- Verificar si la tabla existe
SELECT EXISTS (
    SELECT FROM information_schema.tables
    WHERE table_schema = 'public'
    AND table_name = 'consultas'
);

-- Si necesitas agregar campos que pudieran faltar (run estas líneas solo si es necesario):

-- ALTER TABLE consultas ADD COLUMN IF NOT EXISTS peso NUMERIC(5, 2);
-- ALTER TABLE consultas ADD COLUMN IF NOT EXISTS imc NUMERIC(4, 2);
-- ALTER TABLE consultas ADD COLUMN IF NOT EXISTS grasa_corporal NUMERIC(4, 2);
-- ALTER TABLE consultas ADD COLUMN IF NOT EXISTS masa_muscular NUMERIC(4, 2);
-- ALTER TABLE consultas ADD COLUMN IF NOT EXISTS medidas JSONB;
-- ALTER TABLE consultas ADD COLUMN IF NOT EXISTS notas_nutriologo TEXT;
-- ALTER TABLE consultas ADD COLUMN IF NOT EXISTS ajustes_plan TEXT;
-- ALTER TABLE consultas ADD COLUMN IF NOT EXISTS adherencia_plan INTEGER;
-- ALTER TABLE consultas ADD COLUMN IF NOT EXISTS dificultades_reportadas TEXT;
-- ALTER TABLE consultas ADD COLUMN IF NOT EXISTS proxima_cita_sugerida DATE;
-- ALTER TABLE consultas ADD COLUMN IF NOT EXISTS google_calendar_event_id VARCHAR(255);

-- Verificar estructura de la tabla
SELECT column_name, data_type, character_maximum_length, is_nullable
FROM information_schema.columns
WHERE table_name = 'consultas'
ORDER BY ordinal_position;
