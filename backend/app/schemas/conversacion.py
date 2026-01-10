from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class ConversacionBase(BaseModel):
    """Schema base para Conversacion"""
    paciente_id: UUID
    telefono: str
    mensaje: str
    es_del_paciente: bool


class ConversacionCreate(ConversacionBase):
    """Schema para crear una conversación"""
    intencion: Optional[str] = None
    entidades: Optional[Dict[str, Any]] = None
    twilio_message_sid: Optional[str] = None


class ConversacionResponse(ConversacionBase):
    """Schema para respuesta de conversación"""
    id: UUID
    intencion: Optional[str] = None
    entidades: Optional[Dict[str, Any]] = None
    twilio_message_sid: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class MensajeWhatsApp(BaseModel):
    """Schema para mensaje de WhatsApp entrante (webhook Twilio)"""
    From: str = Field(..., description="Número de teléfono del remitente")
    Body: str = Field(..., description="Contenido del mensaje")
    MessageSid: str = Field(..., description="ID único del mensaje de Twilio")


class RespuestaChatbot(BaseModel):
    """Schema para respuesta del chatbot"""
    respuesta: str
    intencion: str
    entidades: Optional[Dict[str, Any]] = None
    requiere_atencion_humana: bool = False
    accion_ejecutada: Optional[str] = None
