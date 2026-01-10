from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class RecordatorioBase(BaseModel):
    """Schema base para Recordatorio"""
    paciente_id: UUID
    tipo: str = Field(..., max_length=50)
    fecha_programada: datetime
    mensaje: str


class RecordatorioCreate(RecordatorioBase):
    """Schema para crear un recordatorio"""
    mensaje_generado_por_ia: bool = True


class RecordatorioManual(BaseModel):
    """Schema para enviar recordatorio manual"""
    paciente_id: UUID
    mensaje: str


class RecordatorioResponse(RecordatorioBase):
    """Schema para respuesta de recordatorio"""
    id: UUID
    fecha_enviada: Optional[datetime] = None
    mensaje_generado_por_ia: bool
    respuesta_paciente: Optional[str] = None
    fecha_respuesta: Optional[datetime] = None
    estado: str
    twilio_message_sid: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class RecordatorioConPaciente(BaseModel):
    """Schema para recordatorio con información del paciente"""
    id: UUID
    tipo: str
    fecha_programada: datetime
    fecha_enviada: Optional[datetime] = None
    mensaje: str
    estado: str
    respuesta_paciente: Optional[str] = None

    # Información del paciente
    paciente_id: UUID
    paciente_nombre: str
    paciente_telefono: str

    class Config:
        from_attributes = True


class EstadisticasRecordatorios(BaseModel):
    """Schema para estadísticas de recordatorios"""
    total_enviados: int
    total_respondidos: int
    total_pendientes: int
    total_fallidos: int
    tasa_respuesta: float
    promedio_tiempo_respuesta_minutos: Optional[float] = None
