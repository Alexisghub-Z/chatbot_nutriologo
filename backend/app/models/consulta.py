from sqlalchemy import Column, String, Date, TIMESTAMP, Integer, Numeric, Text, text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.database import Base
import uuid


class Consulta(Base):
    """Modelo para consultas médicas"""

    __tablename__ = "consultas"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    paciente_id = Column(UUID(as_uuid=True), ForeignKey("pacientes.id", ondelete="CASCADE"), nullable=False, index=True)
    fecha = Column(TIMESTAMP, nullable=False, index=True)

    # Mediciones
    peso = Column(Numeric(5, 2), nullable=True)
    imc = Column(Numeric(4, 2), nullable=True)
    grasa_corporal = Column(Numeric(4, 2), nullable=True)
    masa_muscular = Column(Numeric(4, 2), nullable=True)
    medidas = Column(JSONB, nullable=True)  # cintura, cadera, brazos, etc

    # Notas de consulta
    notas_nutriologo = Column(Text, nullable=True)
    ajustes_plan = Column(Text, nullable=True)

    # Seguimiento
    adherencia_plan = Column(Integer, nullable=True)  # 1-10
    dificultades_reportadas = Column(Text, nullable=True)

    # Próxima cita
    proxima_cita_sugerida = Column(Date, nullable=True)

    # Integración Google Calendar
    google_calendar_event_id = Column(String(255), nullable=True)

    # Timestamps
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))

    # Relaciones
    paciente = relationship("Paciente", back_populates="consultas")

    def __repr__(self):
        return f"<Consulta {self.paciente_id} - {self.fecha}>"
