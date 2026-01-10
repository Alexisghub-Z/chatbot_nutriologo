from sqlalchemy import Column, String, TIMESTAMP, text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.database import Base
import uuid


class Usuario(Base):
    """Modelo para usuarios del sistema (nutriólogos)"""

    __tablename__ = "usuarios"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nombre = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)

    # Configuración personal
    google_calendar_credentials = Column(JSONB, nullable=True)
    twilio_phone_number = Column(String(20), nullable=True)

    # Horarios de trabajo
    horarios_trabajo = Column(JSONB, nullable=True)

    # Timestamps
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))

    def __repr__(self):
        return f"<Usuario {self.email}>"
