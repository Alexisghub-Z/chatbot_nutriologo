from sqlalchemy import Column, String, TIMESTAMP, Integer, Boolean, Text, text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import uuid


class Cita(Base):
    """Modelo para citas programadas"""

    __tablename__ = "citas"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    paciente_id = Column(UUID(as_uuid=True), ForeignKey("pacientes.id", ondelete="CASCADE"), nullable=False, index=True)

    fecha_hora = Column(TIMESTAMP, nullable=False, index=True)
    duracion_minutos = Column(Integer, default=60)

    tipo = Column(String(50), default="seguimiento")  # 'primera_vez', 'seguimiento', 'urgente'
    estado = Column(String(20), default="confirmada", index=True)  # 'pendiente', 'confirmada', 'cancelada', 'completada'

    # Integración Google Calendar
    google_calendar_event_id = Column(String(255), unique=True, nullable=True)
    google_calendar_link = Column(Text, nullable=True)

    # Recordatorios de la cita
    recordatorio_enviado = Column(Boolean, default=False)
    recordatorio_24h_enviado = Column(Boolean, default=False)

    notas = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))
    updated_at = Column(TIMESTAMP, server_default=text("NOW()"), onupdate=text("NOW()"))

    # Relaciones
    paciente = relationship("Paciente", back_populates="citas")

    def __repr__(self):
        return f"<Cita {self.paciente_id} - {self.fecha_hora}>"
