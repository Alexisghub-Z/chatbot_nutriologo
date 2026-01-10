from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Usuario, Paciente
from app.services.ia_service import IAService
from app.utils.auth import get_current_user
from pydantic import BaseModel

router = APIRouter()


class TestIARequest(BaseModel):
    paciente_id: str
    tipo_mensaje: str = "consulta"  # consulta, checkin, motivacional


class TestAnalisisRequest(BaseModel):
    paciente_id: str
    mensaje: str


@router.post("/generar-mensaje")
async def test_generar_mensaje(
    request: TestIARequest,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Prueba la generación de mensajes con IA

    Tipos disponibles: consulta, checkin, motivacional, cita_24h
    """
    # Obtener paciente
    paciente = db.query(Paciente).filter(Paciente.id == request.paciente_id).first()
    if not paciente:
        return {"error": "Paciente no encontrado"}

    # Crear servicio de IA
    ia_service = IAService()

    # Generar mensaje
    mensaje = await ia_service.generar_mensaje_recordatorio(
        paciente=paciente,
        tipo_recordatorio=request.tipo_mensaje
    )

    return {
        "mensaje_generado": mensaje,
        "paciente": paciente.nombre,
        "tipo": request.tipo_mensaje,
        "modelo_usado": ia_service.model
    }


@router.post("/analizar-mensaje")
async def test_analizar_mensaje(
    request: TestAnalisisRequest,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Prueba el análisis de intención de mensajes con IA

    Ejemplos de mensajes:
    - "Quiero agendar una cita"
    - "Ya me pesé, marqué 72kg"
    - "¿Puedo comer plátano?"
    """
    # Obtener paciente
    paciente = db.query(Paciente).filter(Paciente.id == request.paciente_id).first()
    if not paciente:
        return {"error": "Paciente no encontrado"}

    # Crear servicio de IA
    ia_service = IAService()

    # Analizar mensaje
    analisis = await ia_service.analizar_respuesta_paciente(
        paciente=paciente,
        mensaje_recibido=request.mensaje
    )

    return {
        "mensaje_original": request.mensaje,
        "paciente": paciente.nombre,
        "analisis": analisis,
        "modelo_usado": ia_service.model
    }


@router.post("/respuesta-chatbot")
async def test_respuesta_chatbot(
    request: TestAnalisisRequest,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Prueba completa: analiza mensaje y genera respuesta del chatbot
    """
    # Obtener paciente
    paciente = db.query(Paciente).filter(Paciente.id == request.paciente_id).first()
    if not paciente:
        return {"error": "Paciente no encontrado"}

    # Crear servicio de IA
    ia_service = IAService()

    # 1. Analizar intención
    analisis = await ia_service.analizar_respuesta_paciente(
        paciente=paciente,
        mensaje_recibido=request.mensaje
    )

    # 2. Generar respuesta
    respuesta = await ia_service.generar_respuesta_chatbot(
        intencion=analisis.get("intencion"),
        entidades=analisis.get("entidades", {}),
        paciente=paciente
    )

    return {
        "mensaje_paciente": request.mensaje,
        "intencion_detectada": analisis.get("intencion"),
        "confianza": analisis.get("confianza"),
        "entidades_extraidas": analisis.get("entidades"),
        "respuesta_bot": respuesta,
        "requiere_atencion": analisis.get("requiere_atencion_humana"),
        "modelo_usado": ia_service.model
    }
