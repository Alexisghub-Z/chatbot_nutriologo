# Sistema de Recordatorios Inteligentes para Nutriólogo

Sistema completo de gestión y recordatorios automáticos para consultorio de nutrición con IA, WhatsApp y Google Calendar.

## Características Principales

- 📱 **Recordatorios automáticos por WhatsApp** personalizados con IA
- 🤖 **Chatbot inteligente** para agendar citas y seguimiento
- 📅 **Integración con Google Calendar** bidireccional
- 🧠 **IA (Claude)** para personalización de mensajes y análisis de conversaciones
- 📊 **Panel web** para gestión completa
- 🔔 **Alertas automáticas** para pacientes que requieren atención

## Stack Tecnológico

### Backend
- **Python 3.11+** con FastAPI
- **PostgreSQL 15** como base de datos
- **SQLAlchemy** como ORM
- **Redis** para caché y colas
- **APScheduler** para tareas programadas

### Integraciones
- **Anthropic Claude API** para IA conversacional
- **Twilio WhatsApp API** para mensajería
- **Google Calendar API** para gestión de citas
- **JWT** para autenticación

### Infraestructura
- **Docker & Docker Compose** para contenedores
- **Nginx** como reverse proxy
- Listo para despliegue en VPS

## Estructura del Proyecto

```
chatbot_nutriologo/
├── backend/
│   ├── app/
│   │   ├── models/           # Modelos SQLAlchemy
│   │   ├── schemas/          # Schemas Pydantic
│   │   ├── api/              # Endpoints REST
│   │   ├── services/         # Lógica de negocio
│   │   ├── scheduler/        # Tareas programadas
│   │   ├── utils/            # Utilidades
│   │   ├── config.py         # Configuración
│   │   ├── database.py       # Conexión DB
│   │   └── main.py           # App FastAPI
│   ├── requirements.txt
│   ├── Dockerfile
│   └── init.sql              # Schema de BD
├── frontend/                 # (Pendiente implementar)
├── nginx/
│   └── nginx.conf
├── docker-compose.yml
├── .env.example
└── README.md
```

## Instalación y Configuración

### Requisitos Previos

- Docker y Docker Compose instalados
- Cuenta de Anthropic con API key
- Cuenta de Twilio con WhatsApp habilitado
- Cuenta de Google Cloud con Calendar API habilitada

### Paso 1: Clonar y Configurar

```bash
# Clonar el repositorio
cd /home/alexis/Escritorio/chatbot_nutriologo

# Copiar archivo de variables de entorno
cp .env.example .env

# Editar .env con tus credenciales
nano .env
```

### Paso 2: Configurar Variables de Entorno

Edita el archivo `.env` con tus credenciales reales:

```bash
# Base de datos (dejar como está para desarrollo)
DATABASE_URL=postgresql://nutricion_user:secure_password@db:5432/nutricion_db

# JWT (CAMBIAR en producción)
SECRET_KEY=genera-una-clave-super-segura-aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Anthropic Claude API
ANTHROPIC_API_KEY=sk-ant-api03-TU_API_KEY_AQUI
ANTHROPIC_MODEL=claude-sonnet-4-20250514

# Twilio WhatsApp
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=tu_auth_token_aqui
TWILIO_WHATSAPP_NUMBER=+14155238886
WEBHOOK_URL=https://tu-dominio.com/api/webhooks/twilio

# Google Calendar API
GOOGLE_CLIENT_ID=tu_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=tu_client_secret
GOOGLE_REDIRECT_URI=https://tu-dominio.com/oauth/callback

# Redis
REDIS_URL=redis://redis:6379

# Configuración general
TIMEZONE=America/Mexico_City
ENVIRONMENT=development
DEBUG=True

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### Paso 3: Obtener Credenciales de APIs

#### Anthropic Claude API

1. Ve a https://console.anthropic.com/
2. Crea una cuenta o inicia sesión
3. Ve a "API Keys"
4. Genera una nueva API key
5. Cópiala al `.env` en `ANTHROPIC_API_KEY`

#### Twilio WhatsApp

1. Crea una cuenta en https://www.twilio.com/
2. Ve a "Console" > "Messaging" > "Try it out" > "Send a WhatsApp message"
3. Sigue el proceso de configuración del Sandbox de WhatsApp
4. Obtén:
   - Account SID → `TWILIO_ACCOUNT_SID`
   - Auth Token → `TWILIO_AUTH_TOKEN`
   - WhatsApp Number → `TWILIO_WHATSAPP_NUMBER`
5. Configura el webhook (ver sección de Webhooks más abajo)

#### Google Calendar API

1. Ve a https://console.cloud.google.com/
2. Crea un nuevo proyecto
3. Habilita Google Calendar API
4. Crea credenciales OAuth 2.0
5. Configura la pantalla de consentimiento
6. Añade las credenciales al `.env`

### Paso 4: Iniciar el Sistema

```bash
# Construir e iniciar contenedores
docker-compose up -d

# Ver logs
docker-compose logs -f backend

# Verificar que todo esté corriendo
docker-compose ps
```

Deberías ver:
- `nutricion_db` (PostgreSQL)
- `nutricion_redis` (Redis)
- `nutricion_backend` (FastAPI)
- `nutricion_scheduler` (Tareas programadas)
- `nutricion_nginx` (Reverse proxy)

### Paso 5: Verificar la API

```bash
# Health check
curl http://localhost:8000/health

# Documentación interactiva
# Abre en tu navegador:
http://localhost:8000/docs
```

### Paso 6: Crear Usuario Inicial

```bash
# Usando la documentación interactiva (http://localhost:8000/docs)
# O con curl:

curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "nutriologo@ejemplo.com",
    "nombre": "Dr. Juan Pérez",
    "password": "password123"
  }'
```

Respuesta:
```json
{
  "id": "uuid-aqui",
  "email": "nutriologo@ejemplo.com",
  "nombre": "Dr. Juan Pérez",
  "created_at": "2025-01-09T..."
}
```

### Paso 7: Iniciar Sesión

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "nutriologo@ejemplo.com",
    "password": "password123"
  }'
```

Respuesta:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Guarda este token**, lo necesitarás para todas las peticiones autenticadas.

## Uso de la API

### Autenticación

Todas las rutas (excepto `/auth/login` y `/auth/register`) requieren autenticación JWT.

```bash
# Agregar header Authorization en todas las peticiones:
-H "Authorization: Bearer TU_TOKEN_AQUI"
```

### Crear un Paciente

```bash
curl -X POST "http://localhost:8000/api/pacientes" \
  -H "Authorization: Bearer TU_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "nombre": "María López",
    "telefono": "+5215512345678",
    "email": "maria@ejemplo.com",
    "fecha_nacimiento": "1990-05-15",
    "objetivo": "Bajar peso",
    "peso_inicial": 75.5,
    "peso_meta": 65.0,
    "altura": 1.65,
    "alergias": ["lactosa"],
    "condiciones_medicas": [],
    "frecuencia_seguimiento": 15,
    "recordatorios_activos": true
  }'
```

### Listar Pacientes

```bash
curl -X GET "http://localhost:8000/api/pacientes?activo=true" \
  -H "Authorization: Bearer TU_TOKEN"
```

### Obtener Progreso de un Paciente

```bash
curl -X GET "http://localhost:8000/api/pacientes/{paciente_id}/progreso" \
  -H "Authorization: Bearer TU_TOKEN"
```

## Configuración de Webhooks

### Webhook de Twilio (WhatsApp)

1. Ve a tu consola de Twilio
2. Ve a "Messaging" > "Settings" > "WhatsApp Sandbox"
3. En "When a message comes in", configura:
   ```
   https://tu-dominio.com/api/webhooks/twilio
   ```
   Método: POST

4. Guarda los cambios

**Nota**: En desarrollo local, usa ngrok para exponer tu servidor:
```bash
# Instalar ngrok
brew install ngrok  # macOS
# o descarga de https://ngrok.com

# Exponer puerto 8000
ngrok http 8000

# Usa la URL de ngrok en la configuración del webhook:
# Ejemplo: https://abc123.ngrok.io/api/webhooks/twilio
```

### Webhook de Google Calendar

Para recibir notificaciones de cambios en el calendario:

1. Configura el webhook en tu aplicación
2. Implementa el endpoint `/api/webhooks/google-calendar`
3. Registra el webhook con Google Calendar API

## Base de Datos

### Schema

La base de datos incluye las siguientes tablas principales:

- **usuarios**: Nutriólogos que usan el sistema
- **pacientes**: Pacientes registrados
- **consultas**: Historial de consultas y mediciones
- **citas**: Citas programadas
- **recordatorios**: Recordatorios enviados
- **conversaciones**: Mensajes de WhatsApp
- **configuracion_seguimientos**: Config de recordatorios automáticos
- **templates_mensajes**: Plantillas de mensajes

### Migraciones

El schema se crea automáticamente al iniciar el contenedor de PostgreSQL usando `init.sql`.

Para regenerar la base de datos:
```bash
docker-compose down -v  # Elimina volúmenes
docker-compose up -d    # Recrea contenedores
```

## Servicios Principales

### 1. Servicio de IA (`ia_service.py`)

Funciones principales:
- `generar_mensaje_recordatorio()`: Genera mensajes personalizados
- `analizar_respuesta_paciente()`: Detecta intención del mensaje
- `generar_respuesta_chatbot()`: Genera respuestas automáticas
- `extraer_datos_mensaje()`: Extrae datos estructurados (peso, fecha, etc)

### 2. Servicio de WhatsApp (`whatsapp_service.py`)

Funciones principales:
- `enviar_mensaje()`: Envía mensaje de WhatsApp
- `enviar_mensaje_con_media()`: Envía mensaje con imagen
- `procesar_mensaje_entrante()`: Procesa mensajes recibidos
- `verificar_estado_mensaje()`: Verifica si mensaje fue entregado

### 3. Servicio de Google Calendar (`calendar_service.py`)

Funciones principales:
- `crear_evento()`: Crea cita en Google Calendar
- `obtener_horarios_disponibles()`: Lista horarios libres
- `actualizar_evento()`: Modifica una cita
- `cancelar_evento()`: Cancela una cita

### 4. Chatbot Service (`chatbot_service.py`)

Orquesta toda la conversación:
- Identifica paciente por teléfono
- Analiza intención con IA
- Ejecuta acciones (agendar, reportar progreso, etc)
- Genera y envía respuestas

## Flujos de Uso

### Flujo 1: Paciente Agenda Cita por WhatsApp

1. Paciente envía: "Hola, quiero agendar una cita"
2. Sistema identifica al paciente por teléfono
3. IA analiza la intención → "agendar_cita"
4. Sistema consulta horarios disponibles en Google Calendar
5. Bot responde con opciones de horarios
6. Paciente elige: "El martes a las 10"
7. Sistema crea evento en Google Calendar
8. Guarda cita en BD
9. Confirma al paciente

### Flujo 2: Paciente Reporta su Peso

1. Paciente: "Ya me pesé, marqué 74.5kg"
2. IA detecta intención: "reporte_progreso"
3. IA extrae peso: 74.5
4. Sistema actualiza `peso_actual` en BD
5. Calcula diferencia con último peso
6. Bot genera mensaje motivacional personalizado
7. Envía respuesta al paciente
8. Crea notificación para el nutriólogo

### Flujo 3: Recordatorio Automático

1. Scheduler se ejecuta cada hora (9am - 8pm)
2. Busca pacientes que necesitan recordatorio:
   - Sin consulta en X días
   - Recordatorios activos
3. Para cada paciente:
   - Genera mensaje personalizado con IA
   - Envía por WhatsApp
   - Registra en BD
4. Si paciente responde, entra al flujo de chatbot

## Scheduler (Tareas Programadas)

### Configurar el Scheduler

El scheduler está implementado en `backend/app/scheduler/scheduler.py`.

Tareas automáticas configuradas:
- **Cada hora (9am-8pm)**: Enviar recordatorios pendientes
- **Lunes 9am**: Check-in semanal a pacientes activos
- **Diario 6pm**: Recordatorios de citas del día siguiente

### Personalizar Horarios

Edita `backend/app/scheduler/scheduler.py`:

```python
# Ejemplo: Cambiar hora de check-ins semanales
scheduler.add_job(
    self.procesar_checkins_semanales,
    'cron',
    day_of_week='mon',  # Lunes
    hour=10,            # Cambiar a 10am
    minute=30           # A las 10:30am
)
```

## Testing

### Pruebas Manuales

1. **Enviar recordatorio manual**:
```bash
curl -X POST "http://localhost:8000/api/recordatorios/manual" \
  -H "Authorization: Bearer TU_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "paciente_id": "uuid-del-paciente",
    "mensaje": "Hola! Este es un mensaje de prueba"
  }'
```

2. **Simular mensaje de WhatsApp**:
```bash
curl -X POST "http://localhost:8000/api/webhooks/twilio" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d 'From=whatsapp:+5215512345678' \
  -d 'Body=Hola, quiero agendar una cita' \
  -d 'MessageSid=SM123456'
```

### Tests Automatizados (Pendiente)

Ubicación: `backend/tests/`

Ejecutar:
```bash
docker-compose exec backend pytest
```

## Troubleshooting

### Error: "Database connection failed"

```bash
# Verificar que PostgreSQL esté corriendo
docker-compose ps db

# Ver logs
docker-compose logs db

# Reiniciar contenedor
docker-compose restart db
```

### Error: "Twilio authentication failed"

- Verifica que `TWILIO_ACCOUNT_SID` y `TWILIO_AUTH_TOKEN` sean correctos
- Verifica que el número de WhatsApp esté en formato correcto

### Error: "Claude API rate limit"

- Revisa tu plan de Anthropic
- Implementa rate limiting en el código
- Considera usar caché para respuestas comunes

### Mensajes no se envían

1. Verifica logs del backend:
```bash
docker-compose logs -f backend
```

2. Verifica que el scheduler esté corriendo:
```bash
docker-compose logs -f scheduler
```

3. Verifica configuración de Twilio webhook

## Próximos Pasos de Desarrollo

### Pendientes Backend

1. **Endpoints faltantes**:
   - `/api/citas` (CRUD completo)
   - `/api/consultas` (crear y listar)
   - `/api/recordatorios` (listar, configurar)
   - `/api/conversaciones` (historial)
   - `/api/dashboard` (estadísticas)
   - `/api/webhooks/twilio` (recibir mensajes)

2. **Scheduler**:
   - Implementar todas las tareas programadas
   - Lógica de identificación de pacientes que necesitan seguimiento

3. **Mejoras**:
   - Tests unitarios y de integración
   - Manejo de errores más robusto
   - Logging más detallado
   - Rate limiting
   - Caché con Redis

### Frontend (No Implementado)

El frontend debe incluir:

1. **Autenticación**:
   - Login/logout
   - Protección de rutas

2. **Dashboard**:
   - Estadísticas generales
   - Próximas citas
   - Alertas de pacientes

3. **Gestión de Pacientes**:
   - Lista con búsqueda y filtros
   - Formulario crear/editar
   - Vista detalle con gráficas de progreso

4. **Calendario de Citas**:
   - Vista mensual/semanal
   - Crear/editar/cancelar citas
   - Sincronización con Google Calendar

5. **Conversaciones**:
   - Lista de chats activos
   - Vista de chat tipo WhatsApp
   - Responder manualmente

6. **Configuración**:
   - Templates de mensajes
   - Horarios de trabajo
   - Configuración de APIs

Tecnologías sugeridas:
- React 18 + TypeScript
- Tailwind CSS
- React Query
- React Router
- Recharts (gráficas)

## Despliegue en Producción

### VPS (Ubuntu 22.04)

```bash
# 1. Conectar al VPS
ssh user@tu-servidor.com

# 2. Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 3. Instalar Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 4. Clonar repositorio
git clone tu-repositorio.git
cd chatbot_nutriologo

# 5. Configurar .env con credenciales de producción
nano .env

# 6. Configurar SSL con Let's Encrypt
sudo apt install certbot
sudo certbot certonly --standalone -d tu-dominio.com

# 7. Copiar certificados a nginx/ssl/
sudo cp /etc/letsencrypt/live/tu-dominio.com/fullchain.pem nginx/ssl/
sudo cp /etc/letsencrypt/live/tu-dominio.com/privkey.pem nginx/ssl/

# 8. Actualizar nginx.conf para usar HTTPS

# 9. Iniciar servicios
docker-compose up -d

# 10. Ver logs
docker-compose logs -f
```

### Variables de Entorno en Producción

IMPORTANTE: Cambiar estos valores en producción:
- `SECRET_KEY`: Generar una clave segura única
- `DEBUG`: Establecer en `False`
- `ENVIRONMENT`: Establecer en `production`
- `DATABASE_URL`: Usar credenciales seguras
- Usar PostgreSQL externo (no el contenedor)

## Seguridad

- Usar HTTPS en producción (certificado SSL)
- Cambiar `SECRET_KEY` a un valor único y seguro
- No commitear `.env` al repositorio
- Implementar rate limiting
- Validar firmas de webhooks de Twilio
- Sanitizar todos los inputs
- Usar prepared statements (SQLAlchemy ya lo hace)
- Configurar firewall en el VPS
- Mantener dependencias actualizadas

## Soporte y Contribución

Para reportar bugs o solicitar features, crear un issue en el repositorio.

## Licencia

[Especifica tu licencia aquí]

---

**Desarrollado con Claude Code**
