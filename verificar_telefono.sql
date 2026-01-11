-- Ver el teléfono guardado en la BD
SELECT id, nombre, telefono FROM pacientes WHERE nombre LIKE '%lexi%' OR telefono LIKE '%9515886761%';
