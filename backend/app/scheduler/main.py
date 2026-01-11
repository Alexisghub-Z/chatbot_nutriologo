"""
Scheduler para recordatorios automáticos
Ejecuta tareas programadas en segundo plano
"""
import asyncio
import sys
from pathlib import Path
from datetime import datetime, timedelta
from loguru import logger

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database import SessionLocal
from app.scheduler.tasks import (
    enviar_recordatorios_citas,
    enviar_recordatorios_seguimiento,
    enviar_checkins_semanales,
    procesar_respuestas_pendientes
)


async def main_loop():
    """Loop principal del scheduler"""
    logger.info("🚀 Scheduler de recordatorios iniciado")

    while True:
        try:
            db = SessionLocal()
            hora_actual = datetime.now()

            logger.info(f"⏰ Ejecutando tareas programadas - {hora_actual.strftime('%Y-%m-%d %H:%M:%S')}")

            # Ejecutar tareas en paralelo
            await asyncio.gather(
                enviar_recordatorios_citas(db),
                enviar_recordatorios_seguimiento(db),
                enviar_checkins_semanales(db),
                procesar_respuestas_pendientes(db),
                return_exceptions=True
            )

            db.close()

            # Esperar 1 hora antes de la siguiente ejecución
            logger.info("✅ Tareas completadas. Próxima ejecución en 1 hora.")
            await asyncio.sleep(3600)  # 1 hora (3600 segundos)

        except Exception as e:
            logger.error(f"❌ Error en el loop del scheduler: {e}")
            await asyncio.sleep(300)  # Esperar 5 minutos si hay error


if __name__ == "__main__":
    # Configurar logger
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> - <level>{message}</level>",
        level="INFO"
    )

    # Ejecutar loop
    asyncio.run(main_loop())
