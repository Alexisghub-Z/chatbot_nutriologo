from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime, timedelta
from typing import Optional, List
from app.database import get_db
from app.models import Usuario, Paciente, Cita
from app.schemas.cita import CitaCreate, CitaUpdate, CitaResponse
from app.services.calendar_service import GoogleCalendarService
from app.services.whatsapp_service import WhatsAppService
from app.utils.auth import get_current_user
from app.utils.helpers import get_timezone
from loguru import logger

router = APIRouter()


@router.post("/", response_model=CitaResponse)
async def crear_cita(
    cita_data: CitaCreate,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Crea una nueva cita y opcionalmente la agenda en Google Calendar
    """
    try:
        # Verificar que el paciente existe
        paciente = db.query(Paciente).filter(
            Paciente.id == cita_data.paciente_id,
            Paciente.activo == True
        ).first()

        if not paciente:
            raise HTTPException(status_code=404, detail="Paciente no encontrado")

        # Verificar que no haya solapamiento de citas
        citas_existentes = db.query(Cita).filter(
            Cita.estado.in_(['programada', 'confirmada']),
            or_(
                and_(
                    Cita.fecha_hora >= cita_data.fecha_hora,
                    Cita.fecha_hora < cita_data.fecha_hora + timedelta(minutes=cita_data.duracion_minutos or 60)
                ),
                and_(
                    Cita.fecha_hora < cita_data.fecha_hora,
                    Cita.fecha_hora + timedelta(minutes=60) > cita_data.fecha_hora
                )
            )
        ).first()

        if citas_existentes:
            raise HTTPException(
                status_code=409,
                detail="Ya existe una cita en ese horario"
            )

        # Crear la cita en la base de datos
        nueva_cita = Cita(
            paciente_id=cita_data.paciente_id,
            fecha_hora=cita_data.fecha_hora,
            duracion_minutos=cita_data.duracion_minutos or 60,
            tipo=cita_data.tipo_cita or 'seguimiento',
            notas=f"{cita_data.motivo or ''}\n{cita_data.notas or ''}".strip(),
            estado='programada'
        )

        db.add(nueva_cita)
        db.commit()
        db.refresh(nueva_cita)

        # Crear evento en Google Calendar si está conectado
        if current_user.google_calendar_credentials:
            try:
                calendar_service = GoogleCalendarService(current_user.google_calendar_credentials)

                titulo = f"Cita: {paciente.nombre}"
                descripcion = f"Tipo: {nueva_cita.tipo_cita}\n"
                if nueva_cita.motivo:
                    descripcion += f"Motivo: {nueva_cita.motivo}\n"
                descripcion += f"\nPaciente: {paciente.nombre}\nTel: {paciente.telefono}"

                event_id = await calendar_service.crear_evento(
                    titulo=titulo,
                    descripcion=descripcion,
                    fecha_inicio=nueva_cita.fecha_hora,
                    duracion_minutos=nueva_cita.duracion_minutos,
                    paciente=paciente
                )

                if event_id:
                    nueva_cita.google_calendar_event_id = event_id
                    db.commit()
                    logger.info(f"Cita {nueva_cita.id} creada y sincronizada con Google Calendar")
            except Exception as e:
                logger.error(f"Error al crear evento en Google Calendar: {e}")
                # No fallar si Google Calendar falla

        logger.info(f"Cita creada: {nueva_cita.id} para paciente {paciente.nombre}")

        return nueva_cita

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error al crear cita: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[CitaResponse])
async def listar_citas(
    fecha_desde: Optional[datetime] = None,
    fecha_hasta: Optional[datetime] = None,
    paciente_id: Optional[str] = None,
    estado: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista citas con filtros opcionales
    """
    query = db.query(Cita)

    if fecha_desde:
        query = query.filter(Cita.fecha_hora >= fecha_desde)

    if fecha_hasta:
        query = query.filter(Cita.fecha_hora <= fecha_hasta)

    if paciente_id:
        query = query.filter(Cita.paciente_id == paciente_id)

    if estado:
        query = query.filter(Cita.estado == estado)

    citas = query.order_by(Cita.fecha_hora.desc()).offset(skip).limit(limit).all()

    return citas


@router.get("/{cita_id}", response_model=CitaResponse)
async def obtener_cita(
    cita_id: str,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene una cita específica por ID
    """
    cita = db.query(Cita).filter(
        Cita.id == cita_id
    ).first()

    if not cita:
        raise HTTPException(status_code=404, detail="Cita no encontrada")

    return cita


@router.put("/{cita_id}", response_model=CitaResponse)
async def actualizar_cita(
    cita_id: str,
    cita_data: CitaUpdate,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Actualiza una cita existente
    """
    cita = db.query(Cita).filter(
        Cita.id == cita_id
    ).first()

    if not cita:
        raise HTTPException(status_code=404, detail="Cita no encontrada")

    # Actualizar campos
    update_data = cita_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(cita, field, value)

    db.commit()
    db.refresh(cita)

    # Actualizar en Google Calendar si existe
    if cita.google_calendar_event_id and current_user.google_calendar_credentials:
        try:
            calendar_service = GoogleCalendarService(current_user.google_calendar_credentials)

            cambios = {}
            if 'fecha_hora' in update_data:
                cambios['start'] = {
                    'dateTime': cita.fecha_hora.isoformat(),
                    'timeZone': 'America/Mexico_City'
                }
                cambios['end'] = {
                    'dateTime': (cita.fecha_hora + timedelta(minutes=cita.duracion_minutos)).isoformat(),
                    'timeZone': 'America/Mexico_City'
                }

            if cambios:
                await calendar_service.actualizar_evento(cita.google_calendar_event_id, cambios)
                logger.info(f"Cita {cita.id} actualizada en Google Calendar")
        except Exception as e:
            logger.error(f"Error al actualizar evento en Google Calendar: {e}")

    logger.info(f"Cita actualizada: {cita.id}")
    return cita


@router.delete("/{cita_id}")
async def cancelar_cita(
    cita_id: str,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cancela una cita (soft delete)
    """
    cita = db.query(Cita).filter(
        Cita.id == cita_id
    ).first()

    if not cita:
        raise HTTPException(status_code=404, detail="Cita no encontrada")

    # Marcar como cancelada en lugar de eliminar
    cita.estado = 'cancelada'
    db.commit()

    # Cancelar en Google Calendar si existe
    if cita.google_calendar_event_id and current_user.google_calendar_credentials:
        try:
            calendar_service = GoogleCalendarService(current_user.google_calendar_credentials)
            await calendar_service.cancelar_evento(cita.google_calendar_event_id)
            logger.info(f"Evento de cita {cita.id} cancelado en Google Calendar")
        except Exception as e:
            logger.error(f"Error al cancelar evento en Google Calendar: {e}")

    logger.info(f"Cita cancelada: {cita.id}")

    return {"message": "Cita cancelada exitosamente", "cita_id": cita_id}


@router.post("/{cita_id}/confirmar")
async def confirmar_cita(
    cita_id: str,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Confirma una cita programada
    """
    cita = db.query(Cita).filter(
        Cita.id == cita_id
    ).first()

    if not cita:
        raise HTTPException(status_code=404, detail="Cita no encontrada")

    cita.estado = 'confirmada'
    db.commit()

    logger.info(f"Cita confirmada: {cita.id}")

    return {"message": "Cita confirmada", "cita": cita}


@router.post("/{cita_id}/completar")
async def completar_cita(
    cita_id: str,
    notas_consulta: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Marca una cita como completada
    """
    cita = db.query(Cita).filter(
        Cita.id == cita_id
    ).first()

    if not cita:
        raise HTTPException(status_code=404, detail="Cita no encontrada")

    cita.estado = 'completada'
    if notas_consulta:
        cita.notas = (cita.notas or "") + f"\n\nNotas de consulta: {notas_consulta}"

    db.commit()

    logger.info(f"Cita completada: {cita.id}")

    return {"message": "Cita marcada como completada", "cita": cita}


@router.get("/proximas/hoy")
async def citas_hoy(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene las citas de hoy
    """
    tz = get_timezone()
    hoy_inicio = datetime.now(tz).replace(hour=0, minute=0, second=0, microsecond=0)
    hoy_fin = hoy_inicio + timedelta(days=1)

    citas = db.query(Cita).filter(
        Cita.fecha_hora >= hoy_inicio,
        Cita.fecha_hora < hoy_fin,
        Cita.estado.in_(['programada', 'confirmada'])
    ).order_by(Cita.fecha_hora).all()

    return {
        "fecha": hoy_inicio.date().isoformat(),
        "total": len(citas),
        "citas": citas
    }


@router.get("/proximas/semana")
async def citas_semana(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene las citas de la próxima semana
    """
    tz = get_timezone()
    hoy = datetime.now(tz).replace(hour=0, minute=0, second=0, microsecond=0)
    semana_fin = hoy + timedelta(days=7)

    citas = db.query(Cita).filter(
        Cita.fecha_hora >= hoy,
        Cita.fecha_hora < semana_fin,
        Cita.estado.in_(['programada', 'confirmada'])
    ).order_by(Cita.fecha_hora).all()

    return {
        "periodo": f"{hoy.date()} a {semana_fin.date()}",
        "total": len(citas),
        "citas": citas
    }
