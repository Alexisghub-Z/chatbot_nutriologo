from sqlalchemy import Column, String, Date, TIMESTAMP, Integer, Boolean, Numeric, Text, text, ARRAY
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import uuid


class Paciente(Base):
    """Modelo para pacientes"""

    __tablename__ = "pacientes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nombre = Column(String(100), nullable=False)
    telefono = Column(String(20), unique=True, nullable=False, index=True)
    email = Column(String(100), nullable=True)
    fecha_nacimiento = Column(Date, nullable=True)
    fecha_primera_consulta = Column(TIMESTAMP, nullable=True)
    fecha_ultima_consulta = Column(TIMESTAMP, nullable=True)

    # Información clínica
    objetivo = Column(Text, nullable=True)
    peso_inicial = Column(Numeric(5, 2), nullable=True)
    peso_actual = Column(Numeric(5, 2), nullable=True)
    peso_meta = Column(Numeric(5, 2), nullable=True)
    altura = Column(Numeric(3, 2), nullable=True)

    # Restricciones y alergias (arrays de PostgreSQL)
    alergias = Column(ARRAY(Text), nullable=True)
    restricciones_alimentarias = Column(ARRAY(Text), nullable=True)
    condiciones_medicas = Column(ARRAY(Text), nullable=True)

    # Plan actual
    plan_alimenticio_id = Column(UUID(as_uuid=True), nullable=True)
    notas_generales = Column(Text, nullable=True)

    # Configuración de recordatorios
    frecuencia_seguimiento = Column(Integer, default=15)  # días
    recordatorios_activos = Column(Boolean, default=True)

    # Metadata
    activo = Column(Boolean, default=True, index=True)
    created_at = Column(TIMESTAMP, server_default=text("NOW()"))
    updated_at = Column(TIMESTAMP, server_default=text("NOW()"), onupdate=text("NOW()"))

    # Relaciones
    consultas = relationship("Consulta", back_populates="paciente", cascade="all, delete-orphan")
    citas = relationship("Cita", back_populates="paciente", cascade="all, delete-orphan")
    recordatorios = relationship("Recordatorio", back_populates="paciente", cascade="all, delete-orphan")
    conversaciones = relationship("Conversacion", back_populates="paciente", cascade="all, delete-orphan")
    configuraciones_seguimiento = relationship("ConfiguracionSeguimiento", back_populates="paciente", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Paciente {self.nombre} - {self.telefono}>"

    @property
    def imc(self):
        """Calcula el IMC basado en peso actual y altura"""
        if self.peso_actual and self.altura:
            return round(float(self.peso_actual) / (float(self.altura) ** 2), 2)
        return None

    @property
    def progreso_peso(self):
        """Calcula el progreso de peso"""
        if self.peso_inicial and self.peso_actual:
            return round(float(self.peso_inicial) - float(self.peso_actual), 2)
        return None

    @property
    def porcentaje_progreso(self):
        """Calcula el porcentaje de progreso hacia la meta"""
        if self.peso_inicial and self.peso_actual and self.peso_meta:
            peso_inicial = float(self.peso_inicial)
            peso_actual = float(self.peso_actual)
            peso_meta = float(self.peso_meta)

            peso_perdido = peso_inicial - peso_actual
            peso_objetivo = peso_inicial - peso_meta

            if peso_objetivo != 0:
                return round((peso_perdido / peso_objetivo) * 100, 1)
        return None
