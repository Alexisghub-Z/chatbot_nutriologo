from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models import Usuario, Paciente
from app.services.chatbot_service import ChatbotService
from app.utils.auth import get_current_user
from loguru import logger

router = APIRouter()


class SimularMensajeRequest(BaseModel):
    paciente_id: str
    mensaje: str


@router.post("/simular-conversacion")
async def simular_conversacion(
    request: SimularMensajeRequest,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Endpoint de prueba para simular una conversación de WhatsApp
    Sin necesidad de tener Twilio configurado
    """
    try:
        # Verificar que el paciente existe
        paciente = db.query(Paciente).filter(
            Paciente.id == request.paciente_id,
            Paciente.activo == True
        ).first()

        if not paciente:
            raise HTTPException(status_code=404, detail="Paciente no encontrado")

        # Crear servicio de chatbot
        chatbot = ChatbotService(db)

        # Procesar mensaje (simular WhatsApp)
        resultado = await chatbot.procesar_conversacion(
            telefono=paciente.telefono,
            mensaje=request.mensaje,
            message_sid=f"test_{paciente.id}_{hash(request.mensaje)}"
        )

        return {
            "success": True,
            "paciente": paciente.nombre,
            "mensaje_enviado": request.mensaje,
            "respuesta_bot": resultado.get("respuesta_enviada"),
            "intencion_detectada": resultado.get("intencion"),
            "accion_ejecutada": resultado.get("accion_ejecutada"),
            "requiere_seguimiento": resultado.get("requiere_seguimiento"),
            "nota": "Simulación de conversación - en producción esto vendría de WhatsApp"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error al simular conversación: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/conversaciones/{paciente_id}")
async def obtener_conversaciones(
    paciente_id: str,
    limit: int = 20,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene el historial de conversaciones de un paciente
    """
    from app.models import Conversacion

    # Verificar que el paciente existe
    paciente = db.query(Paciente).filter(
        Paciente.id == paciente_id
    ).first()

    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    # Obtener conversaciones
    conversaciones = db.query(Conversacion).filter(
        Conversacion.paciente_id == paciente_id
    ).order_by(Conversacion.created_at.desc()).limit(limit).all()

    return {
        "paciente": {
            "id": paciente.id,
            "nombre": paciente.nombre,
            "telefono": paciente.telefono
        },
        "total": len(conversaciones),
        "conversaciones": [
            {
                "id": str(c.id),
                "mensaje": c.mensaje,
                "es_del_paciente": c.es_del_paciente,
                "intencion": c.intencion,
                "entidades": c.entidades,
                "created_at": c.created_at.isoformat()
            }
            for c in conversaciones
        ]
    }
