from sqlalchemy import Column, String, TIMESTAMP, Boolean, Text, text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import uuid


class Recordatorio(Base):
    """Modelo para recordatorios enviados a pacientes"""

    __tablename__ = "recordatorios"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    paciente_id = Column(UUID(as_uuid=True), ForeignKey("pacientes.id", ondelete="CASCADE"), nullable=False, index=True)

    tipo = Column(String(50), nullable=False)  # 'consulta', 'checkin', 'motivacional', 'habito', 'solicitud_datos'

    # Programación
    fecha_programada = Column(TIMESTAMP, nullable=False, index=True)
    fecha_enviada = Column(TIMESTAMP, nullable=True)

    # Contenido
    mensaje = Column(Text, nullable=False)
    mensaje_generado_por_ia = Column(Boolean, default=True)

    # Respuesta del paciente
    respuesta_paciente = Column(Text, nullable=True)
    fecha_respuesta = Column(TIMESTAMP, nullable=True)

    # Estado
    estado = Column(String(20), default="pendiente", index=True)  # 'pendiente', 'enviado', 'respondido', 'fallido'

    # IDs externos
    twilio_message_sid = Column(String(100), nullable=True)

    # Timestamps
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))

    # Relaciones
    paciente = relationship("Paciente", back_populates="recordatorios")

    def __repr__(self):
        return f"<Recordatorio {self.tipo} - {self.paciente_id}>"
