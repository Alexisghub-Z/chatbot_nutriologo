from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.database import engine, Base
from loguru import logger
import sys

# Configurar logger
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="DEBUG"  # Forzar DEBUG para ver logs detallados
)

# Crear aplicación FastAPI
app = FastAPI(
    title="Sistema de Recordatorios Nutriólogo",
    description="API para gestión de pacientes, citas y recordatorios automáticos",
    version="1.0.0",
    debug=settings.DEBUG
)

# Configurar CORS - Permitir peticiones desde el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "null"  # Para archivos locales y algunas pruebas
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)


@app.on_event("startup")
async def startup_event():
    """Eventos al iniciar la aplicación"""
    logger.info("🚀 Iniciando aplicación...")
    logger.info(f"Entorno: {settings.ENVIRONMENT}")
    logger.info(f"Debug: {settings.DEBUG}")
    logger.info(f"CORS Origins permitidos: {settings.cors_origins_list}")

    # Crear tablas si no existen
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Base de datos inicializada")
    except Exception as e:
        logger.error(f"❌ Error al inicializar base de datos: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Eventos al cerrar la aplicación"""
    logger.info("👋 Cerrando aplicación...")


@app.get("/")
async def root():
    """Endpoint raíz"""
    return {
        "message": "Sistema de Recordatorios Nutriólogo API",
        "version": "1.0.0",
        "status": "running",
        "environment": settings.ENVIRONMENT
    }


@app.get("/health")
async def health_check():
    """Health check para monitoreo"""
    return {"status": "healthy"}


@app.get("/debug/cors")
async def debug_cors():
    """Debug endpoint para verificar configuración CORS"""
    return {
        "cors_origins_raw": settings.CORS_ORIGINS,
        "cors_origins_list": settings.cors_origins_list,
        "environment": settings.ENVIRONMENT
    }


# Importar y registrar routers
from app.api import auth, pacientes, test_ia, google_auth, calendar, citas, chatbot, scheduler_test, mensajes, webhooks, estadisticas, consultas

app.include_router(auth.router, prefix="/api/auth", tags=["Autenticación"])
app.include_router(pacientes.router, prefix="/api/pacientes", tags=["Pacientes"])
app.include_router(consultas.router, prefix="/api/consultas", tags=["📋 Consultas"])
app.include_router(test_ia.router, prefix="/api/test-ia", tags=["🧪 Test IA (GPT-4o-mini)"])
app.include_router(google_auth.router, prefix="/api/google", tags=["🗓️ Google Calendar Auth"])
app.include_router(calendar.router, prefix="/api/calendar", tags=["📅 Calendario"])
app.include_router(citas.router, prefix="/api/citas", tags=["Citas"])
app.include_router(chatbot.router, prefix="/api/chatbot", tags=["🤖 Chatbot"])
app.include_router(scheduler_test.router, prefix="/api/scheduler-test", tags=["🧪 Test Scheduler"])
app.include_router(mensajes.router, prefix="/api/mensajes", tags=["💬 Mensajes"])
app.include_router(webhooks.router, prefix="/api/webhooks", tags=["📞 Webhooks"])
app.include_router(estadisticas.router, prefix="/api/estadisticas", tags=["📊 Estadísticas y Costos"])

# Routers pendientes de implementar:
# from app.api import recordatorios, conversaciones, dashboard
# app.include_router(recordatorios.router, prefix="/api/recordatorios", tags=["Recordatorios"])
# app.include_router(conversaciones.router, prefix="/api/conversaciones", tags=["Conversaciones"])
# app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])


# Manejador global de errores
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Maneja excepciones no capturadas"""
    logger.error(f"Error no capturado: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Error interno del servidor"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
