from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
from pydantic import BaseModel
from app.database import get_db
from app.models import Usuario, Paciente
from app.services.calendar_service import GoogleCalendarService
from app.utils.auth import get_current_user
from app.utils.helpers import get_timezone
from loguru import logger

router = APIRouter()


class CrearEventoRequest(BaseModel):
    paciente_id: str
    titulo: str
    descripcion: Optional[str] = ""
    fecha_inicio: datetime
    duracion_minutos: int = 60


class DisponibilidadRequest(BaseModel):
    fecha_inicio: datetime
    fecha_fin: datetime
    duracion_cita: int = 60


@router.get("/eventos")
async def listar_eventos(
    fecha_inicio: Optional[str] = None,
    fecha_fin: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista eventos del Google Calendar del usuario
    """
    try:
        # NOTA: Aquí deberías cargar las credenciales guardadas del usuario
        # Por ahora retorno un mensaje de ejemplo

        # TODO: Cargar credenciales desde la BD
        # credentials_dict = current_user.google_credentials

        return {
            "message": "Para usar este endpoint, primero conecta tu Google Calendar en /api/google/login",
            "eventos": [],
            "nota": "Una vez conectado, aquí verás todos tus eventos"
        }

    except Exception as e:
        logger.error(f"Error al listar eventos: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/disponibilidad")
async def obtener_disponibilidad(
    request: DisponibilidadRequest,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene horarios disponibles considerando eventos existentes
    """
    try:
        # TODO: Cargar credenciales desde la BD
        # credentials_dict = current_user.google_credentials

        # Por ahora usar el servicio sin credenciales (retorna horarios default)
        calendar_service = GoogleCalendarService()

        horarios = await calendar_service.obtener_horarios_disponibles(
            fecha_inicio=request.fecha_inicio,
            fecha_fin=request.fecha_fin,
            duracion_cita=request.duracion_cita
        )

        disponibles = [h for h in horarios if h['disponible']]

        return {
            "total_slots": len(horarios),
            "disponibles": len(disponibles),
            "ocupados": len(horarios) - len(disponibles),
            "horarios": horarios[:20],  # Limitar a 20 para no saturar
            "nota": "Estos son horarios por defecto. Conecta Google Calendar para ver disponibilidad real."
        }

    except Exception as e:
        logger.error(f"Error al obtener disponibilidad: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/crear-evento")
async def crear_evento(
    request: CrearEventoRequest,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Crea un evento en Google Calendar
    """
    try:
        # Verificar que el paciente existe y pertenece al usuario
        paciente = db.query(Paciente).filter(
            Paciente.id == request.paciente_id,
            Paciente.nutriologo_id == current_user.id,
            Paciente.activo == True
        ).first()

        if not paciente:
            raise HTTPException(status_code=404, detail="Paciente no encontrado")

        # TODO: Cargar credenciales desde la BD
        # credentials_dict = current_user.google_credentials
        # calendar_service = GoogleCalendarService(credentials_dict)

        calendar_service = GoogleCalendarService()

        event_id = await calendar_service.crear_evento(
            titulo=request.titulo,
            descripcion=request.descripcion,
            fecha_inicio=request.fecha_inicio,
            duracion_minutos=request.duracion_minutos,
            paciente=paciente
        )

        if not event_id:
            raise HTTPException(
                status_code=500,
                detail="No se pudo crear el evento. Conecta tu Google Calendar primero."
            )

        return {
            "message": "Evento creado exitosamente",
            "event_id": event_id,
            "paciente": paciente.nombre,
            "fecha": request.fecha_inicio.isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error al crear evento: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/test-disponibilidad-semana")
async def test_disponibilidad_semana(
    current_user: Usuario = Depends(get_current_user)
):
    """
    Endpoint de prueba para ver disponibilidad de la próxima semana
    """
    try:
        tz = get_timezone()
        hoy = datetime.now(tz)
        fin_semana = hoy + timedelta(days=7)

        calendar_service = GoogleCalendarService()

        horarios = await calendar_service.obtener_horarios_disponibles(
            fecha_inicio=hoy,
            fecha_fin=fin_semana,
            duracion_cita=60,
            hora_inicio_laboral=9,
            hora_fin_laboral=20
        )

        # Agrupar por día
        por_dia = {}
        for horario in horarios:
            fecha = horario['fecha']
            if fecha not in por_dia:
                por_dia[fecha] = []
            por_dia[fecha].append({
                'hora': horario['hora'],
                'disponible': horario['disponible']
            })

        return {
            "periodo": f"{hoy.date()} a {fin_semana.date()}",
            "total_slots": len(horarios),
            "disponibles": len([h for h in horarios if h['disponible']]),
            "por_dia": por_dia,
            "nota": "Horarios por defecto (9am-8pm, lun-vie). Conecta Google Calendar para ver ocupados reales."
        }

    except Exception as e:
        logger.error(f"Error en test de disponibilidad: {e}")
        raise HTTPException(status_code=500, detail=str(e))
