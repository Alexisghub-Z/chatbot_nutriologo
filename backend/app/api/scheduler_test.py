from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Usuario, Recordatorio, Paciente
from app.utils.auth import get_current_user
from app.scheduler.tasks import (
    enviar_recordatorios_citas,
    enviar_recordatorios_seguimiento,
    enviar_checkins_semanales,
    procesar_respuestas_pendientes
)
from loguru import logger

router = APIRouter()


@router.post("/ejecutar-recordatorios-citas")
async def test_recordatorios_citas(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Ejecuta manualmente la tarea de recordatorios de citas
    """
    try:
        logger.info("🧪 Ejecutando recordatorios de citas manualmente")
        await enviar_recordatorios_citas(db)
        return {
            "success": True,
            "message": "Tarea ejecutada. Revisa los logs del backend para ver resultados."
        }
    except Exception as e:
        logger.error(f"Error: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@router.post("/ejecutar-recordatorios-seguimiento")
async def test_recordatorios_seguimiento(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Ejecuta manualmente la tarea de recordatorios de seguimiento
    """
    try:
        logger.info("🧪 Ejecutando recordatorios de seguimiento manualmente")
        await enviar_recordatorios_seguimiento(db)
        return {
            "success": True,
            "message": "Tarea ejecutada. Revisa los logs del backend para ver resultados."
        }
    except Exception as e:
        logger.error(f"Error: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@router.post("/ejecutar-checkins")
async def test_checkins(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Ejecuta manualmente la tarea de check-ins semanales
    """
    try:
        logger.info("🧪 Ejecutando check-ins semanales manualmente")
        await enviar_checkins_semanales(db)
        return {
            "success": True,
            "message": "Tarea ejecutada. Revisa los logs del backend para ver resultados."
        }
    except Exception as e:
        logger.error(f"Error: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@router.post("/ejecutar-todas")
async def test_todas(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Ejecuta TODAS las tareas del scheduler manualmente
    """
    try:
        logger.info("🧪 Ejecutando TODAS las tareas del scheduler manualmente")

        await enviar_recordatorios_citas(db)
        await enviar_recordatorios_seguimiento(db)
        await enviar_checkins_semanales(db)
        await procesar_respuestas_pendientes(db)

        return {
            "success": True,
            "message": "Todas las tareas ejecutadas. Revisa los logs del backend."
        }
    except Exception as e:
        logger.error(f"Error: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/ver-recordatorios-enviados")
async def ver_recordatorios_enviados(
    limit: int = Query(20, ge=1, le=100),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Muestra los últimos recordatorios enviados
    """
    try:
        recordatorios = db.query(Recordatorio).order_by(
            Recordatorio.fecha_enviada.desc()
        ).limit(limit).all()

        resultado = []
        for r in recordatorios:
            paciente = db.query(Paciente).filter(Paciente.id == r.paciente_id).first()

            resultado.append({
                "id": str(r.id),
                "paciente": paciente.nombre if paciente else "Desconocido",
                "telefono": paciente.telefono if paciente else None,
                "tipo": r.tipo,
                "mensaje": r.mensaje,
                "fecha_enviada": r.fecha_enviada.isoformat() if r.fecha_enviada else None,
                "estado": r.estado,
                "twilio_sid": r.twilio_message_sid
            })

        return {
            "success": True,
            "total": len(resultado),
            "recordatorios": resultado
        }
    except Exception as e:
        logger.error(f"Error: {e}")
        return {
            "success": False,
            "error": str(e)
        }
