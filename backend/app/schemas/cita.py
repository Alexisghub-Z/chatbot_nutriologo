from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class CitaBase(BaseModel):
    """Schema base para Cita"""
    paciente_id: UUID
    fecha_hora: datetime
    duracion_minutos: int = Field(60, ge=15, le=180)
    tipo: str = Field("seguimiento", max_length=50)
    notas: Optional[str] = None


class CitaCreate(CitaBase):
    """Schema para crear una cita"""
    pass


class CitaUpdate(BaseModel):
    """Schema para actualizar una cita"""
    fecha_hora: Optional[datetime] = None
    duracion_minutos: Optional[int] = Field(None, ge=15, le=180)
    tipo: Optional[str] = Field(None, max_length=50)
    estado: Optional[str] = Field(None, max_length=20)
    notas: Optional[str] = None


class CitaResponse(CitaBase):
    """Schema para respuesta de cita"""
    id: UUID
    estado: str
    google_calendar_event_id: Optional[str] = None
    google_calendar_link: Optional[str] = None
    recordatorio_enviado: bool
    recordatorio_24h_enviado: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CitaConPaciente(BaseModel):
    """Schema para cita con información del paciente"""
    id: UUID
    fecha_hora: datetime
    duracion_minutos: int
    tipo: str
    estado: str
    notas: Optional[str] = None

    # Información del paciente
    paciente_id: UUID
    paciente_nombre: str
    paciente_telefono: str

    class Config:
        from_attributes = True


class HorarioDisponible(BaseModel):
    """Schema para horarios disponibles"""
    fecha: str  # YYYY-MM-DD
    hora: str  # HH:MM
    disponible: bool
    razon: Optional[str] = None  # "ocupado", "fuera de horario", etc
