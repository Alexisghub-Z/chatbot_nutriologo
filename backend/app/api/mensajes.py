"""API endpoints para mensajes/conversaciones"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Conversacion, Paciente
from app.schemas.mensaje import MensajeResponse
from app.api.auth import get_current_user
from app.models.usuario import Usuario

router = APIRouter()


@router.get("/{paciente_id}", response_model=List[MensajeResponse])
async def obtener_mensajes_paciente(
    paciente_id: str,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Obtener todos los mensajes de un paciente"""
    # Verificar que el paciente existe
    paciente = db.query(Paciente).filter(
        Paciente.id == paciente_id,
        Paciente.activo == True
    ).first()

    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    # Obtener conversaciones ordenadas por fecha
    conversaciones = db.query(Conversacion).filter(
        Conversacion.paciente_id == paciente_id
    ).order_by(Conversacion.created_at.asc()).all()

    # Transformar a formato esperado por el frontend
    mensajes = []
    for conv in conversaciones:
        mensajes.append({
            "id": str(conv.id),
            "paciente_id": str(conv.paciente_id),
            "mensaje": conv.mensaje,
            "es_de_paciente": conv.es_del_paciente,
            "fecha_hora": conv.created_at,
            "plataforma": "whatsapp",
            "respuesta_ia": None,
            "accion_detectada": conv.intencion
        })

    return mensajes
