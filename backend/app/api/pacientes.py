from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from app.database import get_db
from app.models import Usuario, Paciente, Consulta
from app.schemas.paciente import (
    PacienteCreate,
    PacienteUpdate,
    PacienteResponse,
    PacienteListResponse,
    PacienteProgreso,
)
from app.utils.auth import get_current_user
from loguru import logger

router = APIRouter()


@router.get("", response_model=List[PacienteListResponse])
async def listar_pacientes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    activo: Optional[bool] = None,
    busqueda: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Lista todos los pacientes con paginación y filtros

    - **skip**: Número de registros a saltar (paginación)
    - **limit**: Número máximo de registros a retornar
    - **activo**: Filtrar por pacientes activos/inactivos
    - **busqueda**: Buscar por nombre o teléfono
    """
    query = db.query(Paciente)

    # Filtrar por activo
    if activo is not None:
        query = query.filter(Paciente.activo == activo)

    # Buscar por nombre o teléfono
    if busqueda:
        query = query.filter(
            (Paciente.nombre.ilike(f"%{busqueda}%")) |
            (Paciente.telefono.ilike(f"%{busqueda}%"))
        )

    # Ordenar por nombre
    query = query.order_by(Paciente.nombre)

    # Paginación
    pacientes = query.offset(skip).limit(limit).all()

    # Agregar propiedades calculadas
    resultado = []
    for paciente in pacientes:
        paciente_dict = paciente.__dict__.copy()
        paciente_dict['imc'] = paciente.imc
        paciente_dict['progreso_peso'] = paciente.progreso_peso
        resultado.append(PacienteListResponse(**paciente_dict))

    return resultado


@router.get("/{paciente_id}", response_model=PacienteResponse)
async def obtener_paciente(
    paciente_id: UUID,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene los detalles de un paciente específico
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente no encontrado"
        )

    # Agregar propiedades calculadas
    paciente_dict = paciente.__dict__.copy()
    paciente_dict['imc'] = paciente.imc
    paciente_dict['progreso_peso'] = paciente.progreso_peso
    paciente_dict['porcentaje_progreso'] = paciente.porcentaje_progreso

    return PacienteResponse(**paciente_dict)


@router.post("", response_model=PacienteResponse, status_code=status.HTTP_201_CREATED)
async def crear_paciente(
    paciente_data: PacienteCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Crea un nuevo paciente
    """
    # Verificar que el teléfono no esté duplicado
    existing = db.query(Paciente).filter(Paciente.telefono == paciente_data.telefono).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe un paciente con este teléfono"
        )

    # Crear paciente
    nuevo_paciente = Paciente(**paciente_data.model_dump())

    # Si tiene peso inicial, establecer peso actual
    if paciente_data.peso_inicial and not paciente_data.peso_actual:
        nuevo_paciente.peso_actual = paciente_data.peso_inicial

    db.add(nuevo_paciente)
    db.commit()
    db.refresh(nuevo_paciente)

    logger.info(f"Nuevo paciente creado: {nuevo_paciente.nombre} ({nuevo_paciente.id})")

    # Retornar con propiedades calculadas
    paciente_dict = nuevo_paciente.__dict__.copy()
    paciente_dict['imc'] = nuevo_paciente.imc
    paciente_dict['progreso_peso'] = nuevo_paciente.progreso_peso
    paciente_dict['porcentaje_progreso'] = nuevo_paciente.porcentaje_progreso

    return PacienteResponse(**paciente_dict)


@router.put("/{paciente_id}", response_model=PacienteResponse)
async def actualizar_paciente(
    paciente_id: UUID,
    paciente_data: PacienteUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Actualiza un paciente existente
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente no encontrado"
        )

    # Actualizar solo los campos proporcionados
    update_data = paciente_data.model_dump(exclude_unset=True)

    # Verificar teléfono duplicado si se está actualizando
    if "telefono" in update_data:
        existing = db.query(Paciente).filter(
            Paciente.telefono == update_data["telefono"],
            Paciente.id != paciente_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe otro paciente con este teléfono"
            )

    for field, value in update_data.items():
        setattr(paciente, field, value)

    db.commit()
    db.refresh(paciente)

    logger.info(f"Paciente actualizado: {paciente.nombre} ({paciente.id})")

    # Retornar con propiedades calculadas
    paciente_dict = paciente.__dict__.copy()
    paciente_dict['imc'] = paciente.imc
    paciente_dict['progreso_peso'] = paciente.progreso_peso
    paciente_dict['porcentaje_progreso'] = paciente.porcentaje_progreso

    return PacienteResponse(**paciente_dict)


@router.patch("/{paciente_id}", response_model=PacienteResponse)
async def actualizar_parcial_paciente(
    paciente_id: UUID,
    paciente_data: PacienteUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Actualiza parcialmente un paciente (PATCH)
    Útil para actualizar solo notificaciones u otros campos específicos
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente no encontrado"
        )

    # Actualizar solo los campos proporcionados
    update_data = paciente_data.model_dump(exclude_unset=True)

    # Log específico para notificaciones
    if "recordatorios_activos" in update_data:
        estado = "activadas" if update_data["recordatorios_activos"] else "desactivadas"
        logger.info(f"Notificaciones {estado} para paciente: {paciente.nombre} ({paciente.id})")

    for field, value in update_data.items():
        setattr(paciente, field, value)

    db.commit()
    db.refresh(paciente)

    # Retornar con propiedades calculadas
    paciente_dict = paciente.__dict__.copy()
    paciente_dict['imc'] = paciente.imc
    paciente_dict['progreso_peso'] = paciente.progreso_peso
    paciente_dict['porcentaje_progreso'] = paciente.porcentaje_progreso

    return PacienteResponse(**paciente_dict)


@router.delete("/{paciente_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_paciente(
    paciente_id: UUID,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Elimina un paciente (soft delete - marca como inactivo)
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente no encontrado"
        )

    # Soft delete - marcar como inactivo
    paciente.activo = False
    db.commit()

    logger.info(f"Paciente marcado como inactivo: {paciente.nombre} ({paciente.id})")

    return None


@router.get("/{paciente_id}/progreso", response_model=List[PacienteProgreso])
async def obtener_progreso(
    paciente_id: UUID,
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene el historial de progreso (peso, mediciones) de un paciente
    Útil para gráficas
    """
    paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()

    if not paciente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente no encontrado"
        )

    # Obtener consultas ordenadas por fecha
    consultas = db.query(Consulta).filter(
        Consulta.paciente_id == paciente_id
    ).order_by(Consulta.fecha.desc()).limit(limit).all()

    # Convertir a formato para gráfica
    progreso = []
    for consulta in reversed(consultas):  # Invertir para orden cronológico
        progreso.append(PacienteProgreso(
            fecha=consulta.fecha,
            peso=consulta.peso,
            imc=consulta.imc,
            grasa_corporal=consulta.grasa_corporal,
            masa_muscular=consulta.masa_muscular
        ))

    return progreso
