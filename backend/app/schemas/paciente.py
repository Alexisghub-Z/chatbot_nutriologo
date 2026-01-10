from pydantic import BaseModel, Field, EmailStr, field_validator
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID


class PacienteBase(BaseModel):
    """Schema base para Paciente"""
    nombre: str = Field(..., min_length=1, max_length=100)
    telefono: str = Field(..., min_length=10, max_length=20)
    email: Optional[EmailStr] = None
    fecha_nacimiento: Optional[date] = None

    # Información clínica
    objetivo: Optional[str] = None
    peso_inicial: Optional[Decimal] = Field(None, ge=0, le=999.99)
    peso_actual: Optional[Decimal] = Field(None, ge=0, le=999.99)
    peso_meta: Optional[Decimal] = Field(None, ge=0, le=999.99)
    altura: Optional[Decimal] = Field(None, ge=0, le=9.99)

    # Restricciones y alergias
    alergias: Optional[List[str]] = []
    restricciones_alimentarias: Optional[List[str]] = []
    condiciones_medicas: Optional[List[str]] = []

    # Notas
    notas_generales: Optional[str] = None

    # Configuración
    frecuencia_seguimiento: int = Field(15, ge=1, le=365)
    recordatorios_activos: bool = True
    activo: bool = True

    @field_validator('telefono')
    @classmethod
    def validate_telefono(cls, v):
        # Remover espacios y caracteres no numéricos excepto +
        cleaned = ''.join(c for c in v if c.isdigit() or c == '+')
        if len(cleaned) < 10:
            raise ValueError('El teléfono debe tener al menos 10 dígitos')
        return cleaned


class PacienteCreate(PacienteBase):
    """Schema para crear un paciente"""
    pass


class PacienteUpdate(BaseModel):
    """Schema para actualizar un paciente (todos los campos opcionales)"""
    nombre: Optional[str] = Field(None, min_length=1, max_length=100)
    telefono: Optional[str] = Field(None, min_length=10, max_length=20)
    email: Optional[EmailStr] = None
    fecha_nacimiento: Optional[date] = None
    objetivo: Optional[str] = None
    peso_inicial: Optional[Decimal] = Field(None, ge=0, le=999.99)
    peso_actual: Optional[Decimal] = Field(None, ge=0, le=999.99)
    peso_meta: Optional[Decimal] = Field(None, ge=0, le=999.99)
    altura: Optional[Decimal] = Field(None, ge=0, le=9.99)
    alergias: Optional[List[str]] = None
    restricciones_alimentarias: Optional[List[str]] = None
    condiciones_medicas: Optional[List[str]] = None
    notas_generales: Optional[str] = None
    frecuencia_seguimiento: Optional[int] = Field(None, ge=1, le=365)
    recordatorios_activos: Optional[bool] = None
    activo: Optional[bool] = None


class PacienteResponse(PacienteBase):
    """Schema para respuesta de paciente"""
    id: UUID
    fecha_primera_consulta: Optional[datetime] = None
    fecha_ultima_consulta: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    # Propiedades calculadas
    imc: Optional[float] = None
    progreso_peso: Optional[float] = None
    porcentaje_progreso: Optional[float] = None

    class Config:
        from_attributes = True


class PacienteListResponse(BaseModel):
    """Schema para lista de pacientes"""
    id: UUID
    nombre: str
    telefono: str
    email: Optional[str] = None
    objetivo: Optional[str] = None
    peso_actual: Optional[Decimal] = None
    peso_meta: Optional[Decimal] = None
    fecha_ultima_consulta: Optional[datetime] = None
    recordatorios_activos: bool
    activo: bool
    imc: Optional[float] = None
    progreso_peso: Optional[float] = None

    class Config:
        from_attributes = True


class PacienteProgreso(BaseModel):
    """Schema para datos de progreso del paciente"""
    fecha: datetime
    peso: Decimal
    imc: Optional[Decimal] = None
    grasa_corporal: Optional[Decimal] = None
    masa_muscular: Optional[Decimal] = None

    class Config:
        from_attributes = True
