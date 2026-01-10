from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime, date
from decimal import Decimal
from uuid import UUID


class ConsultaBase(BaseModel):
    """Schema base para Consulta"""
    paciente_id: UUID
    fecha: datetime

    # Mediciones
    peso: Optional[Decimal] = Field(None, ge=0, le=999.99)
    imc: Optional[Decimal] = Field(None, ge=0, le=99.99)
    grasa_corporal: Optional[Decimal] = Field(None, ge=0, le=99.99)
    masa_muscular: Optional[Decimal] = Field(None, ge=0, le=999.99)
    medidas: Optional[Dict[str, Any]] = None

    # Notas
    notas_nutriologo: Optional[str] = None
    ajustes_plan: Optional[str] = None
    dificultades_reportadas: Optional[str] = None

    # Seguimiento
    adherencia_plan: Optional[int] = Field(None, ge=1, le=10)
    proxima_cita_sugerida: Optional[date] = None


class ConsultaCreate(ConsultaBase):
    """Schema para crear una consulta"""
    pass


class ConsultaUpdate(BaseModel):
    """Schema para actualizar una consulta"""
    peso: Optional[Decimal] = Field(None, ge=0, le=999.99)
    imc: Optional[Decimal] = Field(None, ge=0, le=99.99)
    grasa_corporal: Optional[Decimal] = Field(None, ge=0, le=99.99)
    masa_muscular: Optional[Decimal] = Field(None, ge=0, le=999.99)
    medidas: Optional[Dict[str, Any]] = None
    notas_nutriologo: Optional[str] = None
    ajustes_plan: Optional[str] = None
    dificultades_reportadas: Optional[str] = None
    adherencia_plan: Optional[int] = Field(None, ge=1, le=10)
    proxima_cita_sugerida: Optional[date] = None


class ConsultaResponse(ConsultaBase):
    """Schema para respuesta de consulta"""
    id: UUID
    google_calendar_event_id: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
