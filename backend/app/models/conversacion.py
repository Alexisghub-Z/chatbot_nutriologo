from sqlalchemy import Column, String, TIMESTAMP, Boolean, Text, text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.database import Base
import uuid


class Conversacion(Base):
    """Modelo para conversaciones con pacientes (chatbot)"""

    __tablename__ = "conversaciones"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    paciente_id = Column(UUID(as_uuid=True), ForeignKey("pacientes.id", ondelete="CASCADE"), nullable=False, index=True)

    telefono = Column(String(20), nullable=False)
    mensaje = Column(Text, nullable=False)
    es_del_paciente = Column(Boolean, nullable=False)

    # Análisis de IA
    intencion = Column(String(50), nullable=True)  # 'agendar_cita', 'consulta', 'reporte_progreso', 'problema', etc
    entidades = Column(JSONB, nullable=True)  # extraídas por IA: fecha, peso, síntomas, etc

    # Metadata
    twilio_message_sid = Column(String(100), nullable=True)

    # Timestamps
    created_at = Column(TIMESTAMP, server_default=text("NOW()"), index=True)

    # Relaciones
    paciente = relationship("Paciente", back_populates="conversaciones")

    def __repr__(self):
        return f"<Conversacion {self.paciente_id} - {self.created_at}>"
