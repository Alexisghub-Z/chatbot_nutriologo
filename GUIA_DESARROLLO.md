# Guía de Desarrollo - Sistema de Recordatorios Nutriólogo

Este documento detalla el estado actual del proyecto y las siguientes tareas a implementar.

## Estado Actual del Proyecto

### ✅ Completado

#### Backend - Infraestructura
- [x] Estructura de carpetas del proyecto
- [x] Dockerfile para backend
- [x] Docker Compose con todos los servicios
- [x] Nginx configurado como reverse proxy
- [x] Variables de entorno (.env.example)
- [x] Configuración de base de datos PostgreSQL
- [x] Schema SQL completo (init.sql)
- [x] Sistema de logging con loguru

#### Backend - Modelos y Schemas
- [x] Modelos SQLAlchemy (8 tablas):
  - Usuario
  - Paciente
  - Consulta
  - Cita
  - Recordatorio
  - Conversacion
  - ConfiguracionSeguimiento
  - TemplateMensaje
- [x] Schemas Pydantic para validación:
  - Auth (login, register, token)
  - Paciente (create, update, response, list, progreso)
  - Cita (create, update, response)
  - Recordatorio (create, manual, response)
  - Conversacion (create, response, mensaje whatsapp)
  - Consulta (create, update, response)
  - Dashboard (estadísticas, alertas)

#### Backend - Autenticación
- [x] Sistema JWT completo
- [x] Hash de passwords con bcrypt
- [x] Endpoints de autenticación:
  - POST /api/auth/register
  - POST /api/auth/login
  - GET /api/auth/me
- [x] Dependency para obtener usuario actual
- [x] Protección de rutas

#### Backend - Servicios
- [x] **IAService** (integración con Claude):
  - Generar mensajes personalizados
  - Analizar intención de mensajes
  - Generar respuestas del chatbot
  - Extraer datos estructurados
  - Prompts específicos para cada tipo de recordatorio

- [x] **WhatsAppService** (integración con Twilio):
  - Enviar mensajes
  - Enviar mensajes con media
  - Procesar mensajes entrantes
  - Verificar estado de mensajes
  - Validar webhooks de Twilio
  - Plantillas de mensajes

- [x] **GoogleCalendarService**:
  - Crear eventos en Calendar
  - Obtener horarios disponibles
  - Actualizar eventos
  - Cancelar eventos
  - Sincronización bidireccional

- [x] **ChatbotService**:
  - Procesar conversaciones completas
  - Identificar paciente por teléfono
  - Coordinar IA, WhatsApp y Calendar
  - Manejar intenciones (agendar cita, reporte progreso, consultas, cancelaciones)
  - Guardar historial de conversaciones

#### Backend - Endpoints
- [x] CRUD completo de Pacientes:
  - GET /api/pacientes (lista con filtros y búsqueda)
  - GET /api/pacientes/{id} (detalle)
  - POST /api/pacientes (crear)
  - PUT /api/pacientes/{id} (actualizar)
  - DELETE /api/pacientes/{id} (soft delete)
  - GET /api/pacientes/{id}/progreso (historial para gráficas)

#### Backend - Utilidades
- [x] Helpers (funciones auxiliares):
  - Manejo de timezone
  - Formateo de teléfonos
  - Cálculo de IMC
  - Verificación de horarios laborales
  - Cálculo de días desde fecha

### ⏳ En Progreso / Pendiente

#### Backend - Endpoints Faltantes

##### 1. Citas (`/api/citas`)

Crear archivo: `backend/app/api/citas.py`

```python
# Endpoints necesarios:
- GET /api/citas                        # Lista con filtros (fecha, paciente, estado)
- GET /api/citas/{id}                   # Detalle
- POST /api/citas                       # Crear (sincroniza con Google Calendar)
- PUT /api/citas/{id}                   # Actualizar
- DELETE /api/citas/{id}                # Cancelar
- GET /api/citas/disponibles            # Horarios disponibles
- POST /api/citas/{id}/confirmar        # Confirmar asistencia
```

Lógica a implementar:
- Al crear cita, crear evento en Google Calendar
- Al actualizar, actualizar en Calendar
- Al cancelar, cancelar en Calendar
- Validar que el horario esté disponible antes de crear
- Enviar confirmación por WhatsApp al crear/modificar

##### 2. Consultas (`/api/consultas`)

Crear archivo: `backend/app/api/consultas.py`

```python
# Endpoints necesarios:
- POST /api/consultas                   # Registrar nueva consulta
- GET /api/consultas                    # Lista con filtros
- GET /api/consultas/{id}               # Detalle
- GET /api/consultas/paciente/{id}      # Historial de un paciente
- PUT /api/consultas/{id}               # Actualizar
```

Lógica a implementar:
- Al crear consulta, actualizar `fecha_ultima_consulta` del paciente
- Si incluye peso, actualizar `peso_actual` del paciente
- Calcular automáticamente IMC si tiene peso y altura
- Sugerir próxima cita basada en frecuencia del paciente

##### 3. Recordatorios (`/api/recordatorios`)

Crear archivo: `backend/app/api/recordatorios.py`

```python
# Endpoints necesarios:
- GET /api/recordatorios                # Lista programados
- GET /api/recordatorios/historial      # Enviados
- POST /api/recordatorios/manual        # Enviar manual
- POST /api/recordatorios/{id}/reenviar # Reenviar
- GET /api/recordatorios/estadisticas   # Tasa de respuesta, etc
- PUT /api/recordatorios/config/{id}    # Modificar configuración de seguimiento
```

Lógica a implementar:
- Envío manual usando WhatsAppService
- Generar mensaje con IA antes de enviar
- Registrar en BD con estado "pendiente" → "enviado"
- Estadísticas de efectividad

##### 4. Conversaciones (`/api/conversaciones`)

Crear archivo: `backend/app/api/conversaciones.py`

```python
# Endpoints necesarios:
- GET /api/conversaciones                       # Lista de pacientes con conversaciones
- GET /api/conversaciones/paciente/{id}         # Historial de chat de un paciente
- POST /api/conversaciones/responder            # Responder manualmente
- GET /api/conversaciones/pendientes            # Conversaciones que requieren atención
```

##### 5. Dashboard (`/api/dashboard`)

Crear archivo: `backend/app/api/dashboard.py`

```python
# Endpoints necesarios:
- GET /api/dashboard/stats              # Estadísticas generales
- GET /api/dashboard/alertas            # Alertas pendientes
- GET /api/dashboard/citas-hoy          # Citas de hoy
- GET /api/dashboard/proximas-citas     # Próximas citas (7 días)
```

Lógica a implementar:
- Contar pacientes activos/inactivos
- Contar citas del día/semana
- Identificar pacientes sin consulta >30 días
- Identificar pacientes sin responder recordatorios
- Calcular tasa de adherencia promedio

##### 6. Webhooks (`/api/webhooks`)

Crear archivo: `backend/app/api/webhooks.py`

```python
# Endpoints necesarios:
- POST /api/webhooks/twilio             # Recibe mensajes de WhatsApp
- POST /api/webhooks/google-calendar    # Recibe cambios de Calendar
```

Lógica webhook de Twilio:
```python
@router.post("/twilio")
async def webhook_twilio(
    request: Request,
    db: Session = Depends(get_db)
):
    # 1. Validar firma de Twilio
    # 2. Extraer datos del mensaje
    # 3. Procesar con ChatbotService
    # 4. Retornar 200 OK
```

#### Backend - Scheduler (Tareas Programadas)

Crear archivo: `backend/app/scheduler/scheduler.py`

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler

class RecordatoriosScheduler:
    def iniciar(self):
        scheduler = AsyncIOScheduler()

        # Recordatorios de consultas (cada hora)
        scheduler.add_job(
            self.procesar_recordatorios_consulta,
            'cron',
            hour='9-20',
            minute=0
        )

        # Check-ins semanales (lunes 9am)
        scheduler.add_job(
            self.procesar_checkins_semanales,
            'cron',
            day_of_week='mon',
            hour=9
        )

        # Recordatorios de citas (diario 6pm)
        scheduler.add_job(
            self.recordatorios_citas_manana,
            'cron',
            hour=18
        )

        scheduler.start()

    async def procesar_recordatorios_consulta(self):
        # 1. Buscar pacientes que necesitan recordatorio:
        #    - fecha_ultima_consulta > frecuencia_seguimiento
        #    - recordatorios_activos = True
        #    - último recordatorio > 3 días
        # 2. Para cada paciente:
        #    - Generar mensaje con IA
        #    - Enviar por WhatsApp
        #    - Registrar en BD
        pass

    async def procesar_checkins_semanales(self):
        # Enviar "¿Cómo fue tu semana?" a todos los pacientes activos
        pass

    async def recordatorios_citas_manana(self):
        # Buscar citas para mañana y enviar recordatorio
        pass
```

Crear archivo: `backend/app/scheduler/__init__.py`

Actualizar `docker-compose.yml` para que el servicio scheduler ejecute:
```yaml
scheduler:
  command: python -m app.scheduler.scheduler
```

#### Frontend (No Implementado)

##### Estructura Sugerida

```
frontend/
├── src/
│   ├── components/
│   │   ├── layout/
│   │   │   ├── Sidebar.tsx
│   │   │   ├── Header.tsx
│   │   │   └── Layout.tsx
│   │   ├── pacientes/
│   │   │   ├── ListaPacientes.tsx
│   │   │   ├── FormPaciente.tsx
│   │   │   ├── DetallePaciente.tsx
│   │   │   └── GraficaProgreso.tsx
│   │   ├── citas/
│   │   │   ├── CalendarioCitas.tsx
│   │   │   └── FormCita.tsx
│   │   ├── conversaciones/
│   │   │   └── ChatPaciente.tsx
│   │   └── dashboard/
│   │       └── Dashboard.tsx
│   ├── pages/
│   │   ├── Login.tsx
│   │   ├── Dashboard.tsx
│   │   ├── Pacientes.tsx
│   │   ├── Citas.tsx
│   │   └── Conversaciones.tsx
│   ├── hooks/
│   │   ├── useAuth.ts
│   │   ├── usePacientes.ts
│   │   └── useCitas.ts
│   ├── services/
│   │   └── api.ts
│   ├── App.tsx
│   └── main.tsx
├── package.json
├── vite.config.ts
└── tailwind.config.js
```

##### Setup Inicial

```bash
cd frontend

# Inicializar proyecto Vite + React + TypeScript
npm create vite@latest . -- --template react-ts

# Instalar dependencias principales
npm install react-router-dom @tanstack/react-query axios

# Instalar Tailwind CSS
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p

# Instalar componentes UI (opcional)
npm install @headlessui/react @heroicons/react

# Instalar para gráficas
npm install recharts

# Instalar para calendario
npm install react-big-calendar date-fns
```

##### Servicio API (`frontend/src/services/api.ts`)

```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor para agregar token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Interceptor para manejar errores 401
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;
```

##### Hook de Autenticación (`frontend/src/hooks/useAuth.ts`)

```typescript
import { useState, useEffect } from 'react';
import api from '../services/api';

export const useAuth = () => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      // Verificar token
      api.get('/api/auth/me')
        .then(res => setUser(res.data))
        .catch(() => localStorage.removeItem('token'))
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (email: string, password: string) => {
    const res = await api.post('/api/auth/login', { email, password });
    localStorage.setItem('token', res.data.access_token);
    const userRes = await api.get('/api/auth/me');
    setUser(userRes.data);
  };

  const logout = () => {
    localStorage.removeItem('token');
    setUser(null);
  };

  return { user, loading, login, logout };
};
```

##### Página de Login (`frontend/src/pages/Login.tsx`)

```typescript
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

export const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await login(email, password);
      navigate('/dashboard');
    } catch (err) {
      setError('Email o contraseña incorrectos');
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100">
      <div className="bg-white p-8 rounded-lg shadow-md w-96">
        <h1 className="text-2xl font-bold mb-6">Sistema Nutrición</h1>
        {error && <div className="bg-red-100 text-red-700 p-3 rounded mb-4">{error}</div>}
        <form onSubmit={handleSubmit}>
          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full p-2 border rounded mb-4"
          />
          <input
            type="password"
            placeholder="Contraseña"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full p-2 border rounded mb-4"
          />
          <button className="w-full bg-blue-500 text-white p-2 rounded hover:bg-blue-600">
            Iniciar Sesión
          </button>
        </form>
      </div>
    </div>
  );
};
```

## Orden Sugerido de Implementación

### Fase 1: Completar Backend Core (2-3 días)
1. Endpoints de citas
2. Endpoints de consultas
3. Endpoints de recordatorios
4. Webhook de Twilio
5. Endpoints de dashboard

### Fase 2: Scheduler y Automatización (1-2 días)
1. Implementar scheduler con APScheduler
2. Tarea de recordatorios de consultas
3. Tarea de check-ins semanales
4. Tarea de recordatorios de citas 24h antes

### Fase 3: Frontend Básico (3-4 días)
1. Setup del proyecto (Vite + React + TS)
2. Autenticación (login/logout)
3. Dashboard con estadísticas
4. CRUD de pacientes con gráficas
5. Lista de citas

### Fase 4: Frontend Avanzado (3-4 días)
1. Calendario de citas
2. Vista de conversaciones
3. Responder mensajes manualmente
4. Configuración de templates

### Fase 5: Testing y Refinamiento (2-3 días)
1. Tests unitarios backend
2. Tests de integración
3. Pruebas end-to-end
4. Optimización de rendimiento

### Fase 6: Deployment (1-2 días)
1. Configurar SSL
2. Configurar dominios
3. Desplegar en VPS
4. Configurar webhooks en producción
5. Monitoreo y logs

## Tips de Desarrollo

### Desarrollo del Backend

1. **Usar la documentación interactiva de FastAPI**:
   - http://localhost:8000/docs (Swagger UI)
   - http://localhost:8000/redoc (ReDoc)

2. **Testing de endpoints con curl o Postman**:
```bash
# Obtener token
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# Usar token en peticiones
curl http://localhost:8000/api/pacientes \
  -H "Authorization: Bearer TU_TOKEN_AQUI"
```

3. **Ver logs en tiempo real**:
```bash
docker-compose logs -f backend
```

4. **Entrar al contenedor para debugging**:
```bash
docker-compose exec backend bash
```

### Desarrollo del Frontend

1. **Configurar proxy en vite.config.ts**:
```typescript
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
});
```

2. **Usar React Query para manejo de estado**:
```typescript
import { useQuery } from '@tanstack/react-query';

const { data, isLoading } = useQuery({
  queryKey: ['pacientes'],
  queryFn: () => api.get('/api/pacientes').then(res => res.data),
});
```

3. **Componentes reutilizables**: Crear componentes genéricos como:
   - `<Button>`
   - `<Input>`
   - `<Modal>`
   - `<Table>`
   - `<Card>`

## Recursos Útiles

### Documentación Oficial
- FastAPI: https://fastapi.tiangolo.com/
- SQLAlchemy: https://docs.sqlalchemy.org/
- Anthropic Claude: https://docs.anthropic.com/
- Twilio WhatsApp: https://www.twilio.com/docs/whatsapp
- Google Calendar API: https://developers.google.com/calendar

### Tutoriales
- React + TypeScript: https://react-typescript-cheatsheet.netlify.app/
- Tailwind CSS: https://tailwindcss.com/docs
- React Query: https://tanstack.com/query/latest

## Problemas Comunes y Soluciones

### Error: "ModuleNotFoundError"
```bash
# Reconstruir imagen de Docker
docker-compose build backend
docker-compose up -d
```

### Cambios en el código no se reflejan
```bash
# Reiniciar el servicio
docker-compose restart backend
```

### Base de datos corrupta
```bash
# Eliminar volumen y recrear
docker-compose down -v
docker-compose up -d
```

### Frontend no se conecta al backend
- Verificar que CORS esté configurado correctamente en backend
- Verificar que VITE_API_URL esté configurado
- Verificar que el proxy esté configurado en vite.config.ts

## Contacto y Soporte

Para preguntas o ayuda con el desarrollo, consultar:
- README.md principal
- Documentación de FastAPI en /docs
- Issues del repositorio

---

¡Buena suerte con el desarrollo! 🚀
