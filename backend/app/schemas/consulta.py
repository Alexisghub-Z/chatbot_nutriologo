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


class ProgresoResponse(BaseModel):
    """Schema para respuesta de progreso del paciente"""
    paciente_id: UUID
    total_consultas: int
    primera_consulta: Optional[datetime] = None
    ultima_consulta: Optional[datetime] = None

    # Progreso de peso
    peso_inicial: Optional[float] = None
    peso_actual: Optional[float] = None
    peso_meta: Optional[float] = None
    peso_perdido: Optional[float] = None
    porcentaje_progreso: Optional[float] = None

    # Historial de peso (para gráfica)
    historial_peso: list[Dict[str, Any]] = Field(default_factory=list)

    # IMC
    imc_inicial: Optional[float] = None
    imc_actual: Optional[float] = None

    # Adherencia promedio
    adherencia_promedio: Optional[float] = None

    class Config:
        json_schema_extra = {
            "example": {
                "paciente_id": "123e4567-e89b-12d3-a456-426614174000",
                "total_consultas": 5,
                "peso_inicial": 80.0,
                "peso_actual": 75.5,
                "peso_meta": 70.0,
                "peso_perdido": 4.5,
                "porcentaje_progreso": 45.0,
                "historial_peso": [
                    {"fecha": "2026-01-01", "peso": 80.0},
                    {"fecha": "2026-01-15", "peso": 78.5}
                ],
                "imc_inicial": 26.8,
                "imc_actual": 25.3,
                "adherencia_promedio": 8.2
            }
        }
