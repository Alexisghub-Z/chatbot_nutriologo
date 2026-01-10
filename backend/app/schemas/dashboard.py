from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from uuid import UUID


class EstadisticasGenerales(BaseModel):
    """Schema para estadísticas generales del dashboard"""
    total_pacientes_activos: int
    total_pacientes_inactivos: int
    citas_hoy: int
    citas_esta_semana: int
    recordatorios_enviados_hoy: int
    conversaciones_pendientes: int
    pacientes_sin_consulta_30_dias: int
    tasa_adherencia_promedio: Optional[float] = None


class AlertaPaciente(BaseModel):
    """Schema para alerta de paciente"""
    paciente_id: UUID
    paciente_nombre: str
    tipo_alerta: str  # 'sin_consulta', 'sin_respuesta', 'peso_preocupante', 'requiere_atencion'
    prioridad: str  # 'baja', 'media', 'alta'
    mensaje: str
    dias_desde_evento: Optional[int] = None
    fecha_alerta: datetime

    class Config:
        from_attributes = True


class ProximaCita(BaseModel):
    """Schema para próximas citas en el dashboard"""
    cita_id: UUID
    paciente_id: UUID
    paciente_nombre: str
    paciente_telefono: str
    fecha_hora: datetime
    tipo: str
    estado: str

    class Config:
        from_attributes = True


class DashboardResponse(BaseModel):
    """Schema completo para respuesta del dashboard"""
    estadisticas: EstadisticasGenerales
    alertas: List[AlertaPaciente]
    proximas_citas: List[ProximaCita]
