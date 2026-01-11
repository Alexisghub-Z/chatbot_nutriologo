"""Schemas para mensajes"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class MensajeResponse(BaseModel):
    id: str
    paciente_id: str
    mensaje: str
    es_de_paciente: bool
    fecha_hora: datetime
    plataforma: str
    respuesta_ia: Optional[str] = None
    accion_detectada: Optional[str] = None

    class Config:
        from_attributes = True
