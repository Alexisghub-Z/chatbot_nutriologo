"""
Schemas de Pydantic para validacion y serializacion
"""

from app.schemas.paciente import (
    PacienteCreate,
    PacienteUpdate,
    PacienteResponse,
    PacienteListResponse,
    PacienteProgreso,
)
from app.schemas.cita import (
    CitaCreate,
    CitaUpdate,
    CitaResponse,
    CitaConPaciente,
    HorarioDisponible,
)
from app.schemas.recordatorio import (
    RecordatorioCreate,
    RecordatorioManual,
    RecordatorioResponse,
    RecordatorioConPaciente,
    EstadisticasRecordatorios,
)
from app.schemas.conversacion import (
    ConversacionCreate,
    ConversacionResponse,
    MensajeWhatsApp,
    RespuestaChatbot,
)
from app.schemas.auth import (
    UsuarioCreate,
    UsuarioUpdate,
    UsuarioResponse,
    Token,
    TokenData,
    LoginRequest,
)
from app.schemas.consulta import (
    ConsultaCreate,
    ConsultaUpdate,
    ConsultaResponse,
)
from app.schemas.dashboard import (
    EstadisticasGenerales,
    AlertaPaciente,
    ProximaCita,
    DashboardResponse,
)

__all__ = [
    # Paciente
    "PacienteCreate",
    "PacienteUpdate",
    "PacienteResponse",
    "PacienteListResponse",
    "PacienteProgreso",
    # Cita
    "CitaCreate",
    "CitaUpdate",
    "CitaResponse",
    "CitaConPaciente",
    "HorarioDisponible",
    # Recordatorio
    "RecordatorioCreate",
    "RecordatorioManual",
    "RecordatorioResponse",
    "RecordatorioConPaciente",
    "EstadisticasRecordatorios",
    # Conversacion
    "ConversacionCreate",
    "ConversacionResponse",
    "MensajeWhatsApp",
    "RespuestaChatbot",
    # Auth
    "UsuarioCreate",
    "UsuarioUpdate",
    "UsuarioResponse",
    "Token",
    "TokenData",
    "LoginRequest",
    # Consulta
    "ConsultaCreate",
    "ConsultaUpdate",
    "ConsultaResponse",
    # Dashboard
    "EstadisticasGenerales",
    "AlertaPaciente",
    "ProximaCita",
    "DashboardResponse",
]
