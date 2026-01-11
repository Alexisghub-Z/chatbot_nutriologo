-- Agregar columna nutriologo_id a la tabla pacientes
ALTER TABLE pacientes
ADD COLUMN IF NOT EXISTS nutriologo_id UUID REFERENCES usuarios(id) ON DELETE CASCADE;

-- Asignar el primer usuario como nutriólogo de todos los pacientes existentes
UPDATE pacientes
SET nutriologo_id = (SELECT id FROM usuarios LIMIT 1)
WHERE nutriologo_id IS NULL;

-- Hacer la columna NOT NULL después de asignar valores
ALTER TABLE pacientes
ALTER COLUMN nutriologo_id SET NOT NULL;

-- Agregar columna nutriologo_id a la tabla citas
ALTER TABLE citas
ADD COLUMN IF NOT EXISTS nutriologo_id UUID REFERENCES usuarios(id) ON DELETE CASCADE;

-- Asignar el nutriólogo basándose en el paciente de la cita
UPDATE citas
SET nutriologo_id = (
    SELECT p.nutriologo_id
    FROM pacientes p
    WHERE p.id = citas.paciente_id
)
WHERE nutriologo_id IS NULL;

-- Hacer la columna NOT NULL después de asignar valores
ALTER TABLE citas
ALTER COLUMN nutriologo_id SET NOT NULL;

-- Crear índices para mejorar performance
CREATE INDEX IF NOT EXISTS idx_pacientes_nutriologo ON pacientes(nutriologo_id);
CREATE INDEX IF NOT EXISTS idx_citas_nutriologo ON citas(nutriologo_id);
