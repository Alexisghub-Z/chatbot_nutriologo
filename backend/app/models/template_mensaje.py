from sqlalchemy import Column, String, TIMESTAMP, Boolean, Text, text, ARRAY
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import uuid


class TemplateMensaje(Base):
    """Modelo para templates de mensajes personalizables"""

    __tablename__ = "templates_mensajes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    tipo = Column(String(50), nullable=False)
    nombre = Column(String(100), nullable=False)

    prompt_base = Column(Text, nullable=False)  # prompt para Claude
    ejemplo_mensaje = Column(Text, nullable=True)

    variables = Column(ARRAY(Text), nullable=True)  # {nombre}, {dias_sin_consulta}, {peso_actual}, etc

    activo = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))

    def __repr__(self):
        return f"<TemplateMensaje {self.nombre}>"
