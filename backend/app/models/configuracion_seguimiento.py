from sqlalchemy import Column, String, TIMESTAMP, Integer, Boolean, Time, text, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import uuid
from datetime import time


class ConfiguracionSeguimiento(Base):
    """Modelo para configuración de seguimientos automáticos"""

    __tablename__ = "configuracion_seguimientos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    paciente_id = Column(UUID(as_uuid=True), ForeignKey("pacientes.id", ondelete="CASCADE"), nullable=False, index=True)

    tipo = Column(String(50), nullable=False)  # 'consulta', 'checkin_semanal', 'pesaje', 'hidratacion', etc
    activo = Column(Boolean, default=True)
    frecuencia_dias = Column(Integer, nullable=True)

    # Horarios permitidos
    hora_inicio = Column(Time, default=time(9, 0))  # 09:00
    hora_fin = Column(Time, default=time(20, 0))  # 20:00
    dias_semana = Column(ARRAY(Integer), nullable=True)  # 1=Lunes, 7=Domingo

    # Ejecución
    ultima_ejecucion = Column(TIMESTAMP, nullable=True)
    proxima_ejecucion = Column(TIMESTAMP, nullable=True)

    # Timestamps
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))
    updated_at = Column(TIMESTAMP, server_default=text("NOW()"), onupdate=text("NOW()"))

    # Relaciones
    paciente = relationship("Paciente", back_populates="configuraciones_seguimiento")

    def __repr__(self):
        return f"<ConfiguracionSeguimiento {self.tipo} - {self.paciente_id}>"
