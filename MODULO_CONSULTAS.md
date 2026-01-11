# Módulo de Consultas Médicas

Sistema completo para registrar y dar seguimiento a consultas nutricionales.

## Características Implementadas

### Backend (FastAPI)

#### API Endpoints

**Base URL**: `/api/consultas`

1. **POST /** - Crear nueva consulta
   - Registra peso, IMC, medidas corporales, notas
   - Calcula IMC automáticamente si hay peso y altura
   - Actualiza peso actual del paciente

2. **GET /** - Listar consultas
   - Filtros: `paciente_id`, `fecha_desde`, `fecha_hasta`
   - Paginación: `skip`, `limit`

3. **GET /paciente/{paciente_id}** - Consultas de un paciente
   - Todas las consultas ordenadas por fecha (más reciente primero)

4. **GET /paciente/{paciente_id}/progreso** - Progreso del paciente
   - Total de consultas
   - Peso inicial, actual, meta
   - Peso perdido y porcentaje de progreso
   - Historial de peso para gráficas
   - IMC inicial y actual
   - Adherencia promedio

5. **GET /{consulta_id}** - Obtener consulta específica

6. **PUT /{consulta_id}** - Actualizar consulta

7. **DELETE /{consulta_id}** - Eliminar consulta

8. **GET /estadisticas/resumen** - Estadísticas generales
   - Total de consultas
   - Consultas del último mes
   - Adherencia promedio

#### Modelos de Datos

**Consulta**:
```python
- id: UUID
- paciente_id: UUID
- fecha: TIMESTAMP
- peso: Decimal (kg)
- imc: Decimal
- grasa_corporal: Decimal (%)
- masa_muscular: Decimal (%)
- medidas: JSONB (cintura, cadera, brazos, piernas, pecho)
- notas_nutriologo: Text
- ajustes_plan: Text
- adherencia_plan: Integer (1-10)
- dificultades_reportadas: Text
- proxima_cita_sugerida: Date
- google_calendar_event_id: String
- created_at: TIMESTAMP
```

### Frontend (React + TypeScript)

#### Página Principal: `/consultas`

**Características**:

1. **Selector de Paciente**
   - Dropdown para seleccionar paciente
   - Se puede pasar `?paciente_id=XXX` en la URL

2. **Formulario de Nueva Consulta**
   - Secciones organizadas:
     - Mediciones Básicas (peso, grasa, músculo)
     - Medidas Corporales (7 medidas en cm)
     - Notas y Seguimiento
   - Validación de campos obligatorios
   - Cálculo automático de IMC

3. **Vista de Progreso** (Tab 1)
   - 9 tarjetas de estadísticas:
     - Total consultas
     - Peso inicial/actual/meta
     - Peso perdido
     - Porcentaje de progreso
     - IMC inicial/actual
     - Adherencia promedio
   - **Gráfica de Evolución de Peso**
     - LineChart con Recharts
     - Eje X: Fechas
     - Eje Y: Peso en kg
     - Tooltip con información detallada
     - Responsive

4. **Vista de Historial** (Tab 2)
   - Lista de todas las consultas
   - Cards con:
     - Fecha de consulta
     - Badges con datos clave
     - Notas del nutriólogo
     - Ajustes al plan
     - Dificultades reportadas
     - Medidas corporales
     - Próxima cita sugerida

## Cómo Usar

### Registrar Nueva Consulta

1. Navegar a **Consultas** en el menú
2. Seleccionar paciente del dropdown
3. Click en **"+ Nueva Consulta"**
4. Llenar formulario (mínimo peso es obligatorio)
5. Click en **"Guardar Consulta"**

### Ver Progreso de Paciente

1. Seleccionar paciente
2. Tab **"Progreso"**
3. Ver estadísticas y gráfica de peso

### Ver Historial

1. Seleccionar paciente
2. Tab **"Historial"**
3. Ver todas las consultas en orden cronológico inverso

## Integración con el Sistema

### Actualización Automática de Peso

Cuando se registra una consulta con peso:
- Se actualiza `paciente.peso_actual`
- Se actualiza `paciente.fecha_ultimo_peso`
- Si es la primera consulta, se establece `paciente.peso_inicial`

### Cálculo Automático de IMC

Si se proporciona peso y el paciente tiene altura registrada:
```python
IMC = peso (kg) / (altura (m))²
```

### Integración con Google Calendar (Futuro)

El campo `google_calendar_event_id` está preparado para sincronizar consultas con eventos de calendario.

## Estructura de Archivos

```
backend/
├── app/
│   ├── api/
│   │   └── consultas.py          # Endpoints de API
│   ├── models/
│   │   └── consulta.py            # Modelo SQLAlchemy
│   └── schemas/
│       └── consulta.py            # Schemas Pydantic
└── migrations/
    └── add_consultas_table.sql    # Migración (verificación)

frontend/
└── src/
    ├── pages/
    │   ├── Consultas.tsx          # Componente principal
    │   └── Consultas.css          # Estilos
    ├── types/
    │   └── index.ts               # Tipos TypeScript
    ├── App.tsx                    # Ruta agregada
    └── components/
        └── Layout.tsx             # Link en menú
```

## Dependencias Agregadas

### Frontend

- **recharts**: `^2.10.3` - Librería de gráficas para React

Instalar con:
```bash
cd frontend
npm install
```

## Testing

### Backend

```bash
# Test endpoint de creación
curl -X POST "http://localhost:8000/api/consultas" \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "paciente_id": "UUID_PACIENTE",
    "peso": 75.5,
    "notas_nutriologo": "Consulta de prueba"
  }'

# Test endpoint de progreso
curl "http://localhost:8000/api/consultas/paciente/UUID_PACIENTE/progreso" \
  -H "Authorization: Bearer TOKEN"
```

### Frontend

1. Iniciar dev server:
```bash
cd frontend
npm run dev
```

2. Navegar a: `http://localhost:5173/consultas`

3. Probar:
   - Crear consulta nueva
   - Ver gráfica de progreso
   - Ver historial

## Próximas Mejoras

- [ ] Exportar datos a PDF
- [ ] Comparativa de medidas (antes/después)
- [ ] Gráfica de IMC además de peso
- [ ] Gráfica de adherencia a lo largo del tiempo
- [ ] Fotos de progreso (antes/después)
- [ ] Sincronización con Google Calendar
- [ ] Notificaciones de próxima cita sugerida
- [ ] Filtros avanzados en historial
- [ ] Búsqueda de consultas por notas

## Notas Técnicas

### Manejo de Tipos Decimal

- Backend usa `Numeric` de SQLAlchemy para precisión
- Frontend usa `number` de TypeScript
- Conversión automática en serialización JSON

### Responsividad

- Diseño mobile-first
- Breakpoint principal: 768px
- Grid adaptable para stats y formularios

### Performance

- Paginación en lista de consultas
- Límite de 50 consultas por request
- Gráfica solo renderiza datos necesarios
- Lazy loading de progreso (solo cuando se selecciona tab)

## Soporte

Para dudas o problemas con el módulo de consultas, revisar:
1. Logs del backend: `docker-compose logs backend`
2. Console del navegador para errores de frontend
3. Documentación interactiva: `http://localhost:8000/docs`
