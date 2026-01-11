from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from typing import Optional, List
from app.database import get_db
from app.models import Usuario, Paciente, Consulta
from app.schemas.consulta import ConsultaCreate, ConsultaUpdate, ConsultaResponse, ProgresoResponse
from app.utils.auth import get_current_user
from app.utils.helpers import get_timezone
from loguru import logger

router = APIRouter()


@router.post("/", response_model=ConsultaResponse)
async def crear_consulta(
    consulta_data: ConsultaCreate,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Crea una nueva consulta médica
    """
    try:
        # Verificar que el paciente existe
        paciente = db.query(Paciente).filter(
            Paciente.id == consulta_data.paciente_id,
            Paciente.activo == True
        ).first()

        if not paciente:
            raise HTTPException(status_code=404, detail="Paciente no encontrado")

        # Calcular IMC si no se proporciona pero hay peso y altura
        imc = consulta_data.imc
        if not imc and consulta_data.peso and paciente.altura:
            # IMC = peso (kg) / altura (m)²
            altura_metros = float(paciente.altura)
            peso_kg = float(consulta_data.peso)
            imc = peso_kg / (altura_metros ** 2)
            imc = round(imc, 2)

        # Crear la consulta
        nueva_consulta = Consulta(
            paciente_id=consulta_data.paciente_id,
            fecha=consulta_data.fecha,
            peso=consulta_data.peso,
            imc=imc,
            grasa_corporal=consulta_data.grasa_corporal,
            masa_muscular=consulta_data.masa_muscular,
            medidas=consulta_data.medidas.model_dump() if consulta_data.medidas else None,
            notas_nutriologo=consulta_data.notas_nutriologo,
            ajustes_plan=consulta_data.ajustes_plan,
            adherencia_plan=consulta_data.adherencia_plan,
            dificultades_reportadas=consulta_data.dificultades_reportadas,
            proxima_cita_sugerida=consulta_data.proxima_cita_sugerida
        )

        db.add(nueva_consulta)
        db.commit()
        db.refresh(nueva_consulta)

        # Actualizar peso actual del paciente si se registró peso
        if consulta_data.peso:
            paciente.peso_actual = consulta_data.peso
            paciente.fecha_ultimo_peso = datetime.now(get_timezone())

            # Si es la primera consulta, establecer peso inicial
            if not paciente.peso_inicial:
                paciente.peso_inicial = consulta_data.peso

            db.commit()

        logger.info(f"Consulta creada: {nueva_consulta.id} para paciente {paciente.nombre}")

        return nueva_consulta

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error al crear consulta: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[ConsultaResponse])
async def listar_consultas(
    paciente_id: Optional[str] = None,
    fecha_desde: Optional[datetime] = None,
    fecha_hasta: Optional[datetime] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista consultas con filtros opcionales
    """
    query = db.query(Consulta)

    if paciente_id:
        query = query.filter(Consulta.paciente_id == paciente_id)

    if fecha_desde:
        query = query.filter(Consulta.fecha >= fecha_desde)

    if fecha_hasta:
        query = query.filter(Consulta.fecha <= fecha_hasta)

    consultas = query.order_by(desc(Consulta.fecha)).offset(skip).limit(limit).all()

    return consultas


@router.get("/paciente/{paciente_id}", response_model=List[ConsultaResponse])
async def obtener_consultas_paciente(
    paciente_id: str,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene todas las consultas de un paciente específico
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    consultas = db.query(Consulta).filter(
        Consulta.paciente_id == paciente_id
    ).order_by(desc(Consulta.fecha)).all()

    return consultas


@router.get("/paciente/{paciente_id}/progreso", response_model=ProgresoResponse)
async def obtener_progreso_paciente(
    paciente_id: str,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene el progreso completo del paciente con datos para gráficas
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    # Obtener todas las consultas del paciente
    consultas = db.query(Consulta).filter(
        Consulta.paciente_id == paciente_id
    ).order_by(Consulta.fecha).all()

    # Calcular estadísticas
    total_consultas = len(consultas)
    primera_consulta = consultas[0].fecha if consultas else None
    ultima_consulta = consultas[-1].fecha if consultas else None

    # Historial de peso (para gráfica)
    historial_peso = []
    for consulta in consultas:
        if consulta.peso:
            historial_peso.append({
                "fecha": consulta.fecha.isoformat(),
                "peso": float(consulta.peso),
                "imc": float(consulta.imc) if consulta.imc else None
            })

    # Peso inicial y actual
    peso_inicial = float(paciente.peso_inicial) if paciente.peso_inicial else None
    peso_actual = float(paciente.peso_actual) if paciente.peso_actual else None
    peso_meta = float(paciente.peso_meta) if paciente.peso_meta else None

    # Calcular peso perdido y progreso
    peso_perdido = None
    porcentaje_progreso = None
    if peso_inicial and peso_actual:
        peso_perdido = peso_inicial - peso_actual

        if peso_meta:
            total_a_perder = peso_inicial - peso_meta
            if total_a_perder > 0:
                porcentaje_progreso = round((peso_perdido / total_a_perder) * 100, 1)

    # IMC inicial y actual
    imc_inicial = None
    imc_actual = None
    if historial_peso:
        if historial_peso[0]["imc"]:
            imc_inicial = historial_peso[0]["imc"]
        if historial_peso[-1]["imc"]:
            imc_actual = historial_peso[-1]["imc"]

    # Adherencia promedio
    adherencias = [c.adherencia_plan for c in consultas if c.adherencia_plan]
    adherencia_promedio = round(sum(adherencias) / len(adherencias), 1) if adherencias else None

    return ProgresoResponse(
        paciente_id=paciente_id,
        total_consultas=total_consultas,
        primera_consulta=primera_consulta,
        ultima_consulta=ultima_consulta,
        peso_inicial=peso_inicial,
        peso_actual=peso_actual,
        peso_meta=peso_meta,
        peso_perdido=peso_perdido,
        porcentaje_progreso=porcentaje_progreso,
        historial_peso=historial_peso,
        imc_inicial=imc_inicial,
        imc_actual=imc_actual,
        adherencia_promedio=adherencia_promedio
    )


@router.get("/{consulta_id}", response_model=ConsultaResponse)
async def obtener_consulta(
    consulta_id: str,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene una consulta específica por ID
    """
    consulta = db.query(Consulta).filter(Consulta.id == consulta_id).first()

    if not consulta:
        raise HTTPException(status_code=404, detail="Consulta no encontrada")

    return consulta


@router.put("/{consulta_id}", response_model=ConsultaResponse)
async def actualizar_consulta(
    consulta_id: str,
    consulta_data: ConsultaUpdate,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Actualiza una consulta existente
    """
    consulta = db.query(Consulta).filter(Consulta.id == consulta_id).first()

    if not consulta:
        raise HTTPException(status_code=404, detail="Consulta no encontrada")

    # Actualizar campos proporcionados
    update_data = consulta_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(consulta, field, value)

    db.commit()
    db.refresh(consulta)

    logger.info(f"Consulta actualizada: {consulta.id}")
    return consulta


@router.delete("/{consulta_id}")
async def eliminar_consulta(
    consulta_id: str,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Elimina una consulta
    """
    consulta = db.query(Consulta).filter(Consulta.id == consulta_id).first()

    if not consulta:
        raise HTTPException(status_code=404, detail="Consulta no encontrada")

    db.delete(consulta)
    db.commit()

    logger.info(f"Consulta eliminada: {consulta_id}")

    return {"message": "Consulta eliminada exitosamente", "consulta_id": consulta_id}


@router.get("/estadisticas/resumen")
async def estadisticas_consultas(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtiene estadísticas generales de consultas
    """
    tz = get_timezone()
    hoy = datetime.now(tz).replace(hour=0, minute=0, second=0, microsecond=0)
    hace_30_dias = hoy - timedelta(days=30)

    total_consultas = db.query(func.count(Consulta.id)).scalar()
    consultas_mes = db.query(func.count(Consulta.id)).filter(
        Consulta.fecha >= hace_30_dias
    ).scalar()

    # Promedio de adherencia
    adherencia_promedio = db.query(func.avg(Consulta.adherencia_plan)).filter(
        Consulta.adherencia_plan.isnot(None)
    ).scalar()

    return {
        "total_consultas": total_consultas,
        "consultas_ultimo_mes": consultas_mes,
        "adherencia_promedio": round(float(adherencia_promedio), 1) if adherencia_promedio else None
    }
