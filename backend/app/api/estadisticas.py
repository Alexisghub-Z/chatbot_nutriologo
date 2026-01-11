from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta
from typing import Optional
from app.database import get_db
from app.models import Usuario, Recordatorio, Paciente, Conversacion
from app.utils.auth import get_current_user
from app.utils.helpers import get_timezone, get_now
from app.utils.costos import CalculadoraCostos
from loguru import logger

router = APIRouter()


@router.get("/costos/resumen")
async def obtener_resumen_costos(
    dias: int = Query(30, ge=1, le=365, description="Días a analizar"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene un resumen de costos de mensajes WhatsApp

    - **dias**: Período a analizar (default: últimos 30 días)

    Retorna:
    - Costo total del período
    - Desglose por tipo de mensaje
    - Total de mensajes enviados
    - Costo promedio por mensaje
    - Proyección mensual
    """
    try:
        ahora = get_now()
        fecha_inicio = ahora - timedelta(days=dias)

        # Obtener todos los recordatorios del período
        recordatorios = db.query(Recordatorio).filter(
            Recordatorio.fecha_enviada >= fecha_inicio,
            Recordatorio.estado == 'enviado'
        ).all()

        # Calcular totales
        total_mensajes = len(recordatorios)
        costo_total = sum(float(r.costo_total or 0) for r in recordatorios)
        costo_twilio_total = sum(float(r.costo_twilio or 0) for r in recordatorios)
        costo_meta_total = sum(float(r.costo_meta or 0) for r in recordatorios)

        # Desglose por tipo
        desglose_tipo = {}
        for rec in recordatorios:
            tipo = rec.tipo
            if tipo not in desglose_tipo:
                desglose_tipo[tipo] = {
                    "cantidad": 0,
                    "costo": 0.0,
                    "costo_promedio": 0.0
                }
            desglose_tipo[tipo]["cantidad"] += 1
            desglose_tipo[tipo]["costo"] += float(rec.costo_total or 0)

        # Calcular promedios
        for tipo in desglose_tipo:
            if desglose_tipo[tipo]["cantidad"] > 0:
                desglose_tipo[tipo]["costo_promedio"] = round(
                    desglose_tipo[tipo]["costo"] / desglose_tipo[tipo]["cantidad"],
                    5
                )
            desglose_tipo[tipo]["costo"] = round(desglose_tipo[tipo]["costo"], 2)

        # Mensajes en ventana de servicio (más económicos)
        mensajes_ventana = sum(1 for r in recordatorios if r.en_ventana_servicio)
        ahorro_ventana = mensajes_ventana * 0.0085  # Ahorro por usar ventana de servicio

        # Proyección mensual (normalizar al período de 30 días)
        factor_normalizacion = 30 / dias if dias != 30 else 1
        proyeccion_mensual = {
            "mensajes_estimados": int(total_mensajes * factor_normalizacion),
            "costo_estimado": round(costo_total * factor_normalizacion, 2)
        }

        # Estadísticas diarias
        costo_promedio_dia = round(costo_total / dias, 2) if dias > 0 else 0
        mensajes_promedio_dia = round(total_mensajes / dias, 1) if dias > 0 else 0

        return {
            "periodo": {
                "dias": dias,
                "fecha_inicio": fecha_inicio.isoformat(),
                "fecha_fin": ahora.isoformat()
            },
            "totales": {
                "mensajes_enviados": total_mensajes,
                "costo_total": round(costo_total, 2),
                "costo_twilio": round(costo_twilio_total, 2),
                "costo_meta": round(costo_meta_total, 2),
                "costo_promedio_mensaje": round(costo_total / total_mensajes, 5) if total_mensajes > 0 else 0
            },
            "desglose_por_tipo": desglose_tipo,
            "optimizacion": {
                "mensajes_en_ventana_servicio": mensajes_ventana,
                "porcentaje_ventana": round((mensajes_ventana / total_mensajes * 100), 1) if total_mensajes > 0 else 0,
                "ahorro_estimado": round(ahorro_ventana, 2)
            },
            "promedios_diarios": {
                "mensajes": mensajes_promedio_dia,
                "costo": costo_promedio_dia
            },
            "proyeccion_mensual": proyeccion_mensual
        }

    except Exception as e:
        logger.error(f"Error al obtener resumen de costos: {e}")
        return {
            "error": str(e),
            "totales": {
                "mensajes_enviados": 0,
                "costo_total": 0,
                "costo_twilio": 0,
                "costo_meta": 0
            }
        }


@router.get("/costos/historico")
async def obtener_historico_costos(
    meses: int = Query(6, ge=1, le=12, description="Meses de historial"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene el histórico de costos por mes para gráficas

    - **meses**: Cantidad de meses hacia atrás (default: 6)

    Retorna serie temporal con costos y mensajes por mes
    """
    try:
        ahora = get_now()
        fecha_inicio = ahora - timedelta(days=meses * 30)

        # Query agrupado por mes
        resultados = db.query(
            extract('year', Recordatorio.fecha_enviada).label('anio'),
            extract('month', Recordatorio.fecha_enviada).label('mes'),
            func.count(Recordatorio.id).label('total_mensajes'),
            func.sum(Recordatorio.costo_total).label('costo_total'),
            func.sum(Recordatorio.costo_twilio).label('costo_twilio'),
            func.sum(Recordatorio.costo_meta).label('costo_meta')
        ).filter(
            Recordatorio.fecha_enviada >= fecha_inicio,
            Recordatorio.estado == 'enviado'
        ).group_by(
            extract('year', Recordatorio.fecha_enviada),
            extract('month', Recordatorio.fecha_enviada)
        ).order_by(
            extract('year', Recordatorio.fecha_enviada),
            extract('month', Recordatorio.fecha_enviada)
        ).all()

        # Formatear resultados
        historico = []
        for row in resultados:
            historico.append({
                "anio": int(row.anio),
                "mes": int(row.mes),
                "mes_nombre": datetime(int(row.anio), int(row.mes), 1).strftime("%B %Y"),
                "total_mensajes": int(row.total_mensajes),
                "costo_total": round(float(row.costo_total or 0), 2),
                "costo_twilio": round(float(row.costo_twilio or 0), 2),
                "costo_meta": round(float(row.costo_meta or 0), 2),
                "costo_promedio": round(float(row.costo_total or 0) / int(row.total_mensajes), 5) if row.total_mensajes > 0 else 0
            })

        return {
            "periodo": {
                "meses": meses,
                "fecha_inicio": fecha_inicio.isoformat(),
                "fecha_fin": ahora.isoformat()
            },
            "historico": historico,
            "total_periodo": {
                "mensajes": sum(h["total_mensajes"] for h in historico),
                "costo": round(sum(h["costo_total"] for h in historico), 2)
            }
        }

    except Exception as e:
        logger.error(f"Error al obtener histórico de costos: {e}")
        return {
            "error": str(e),
            "historico": []
        }


@router.get("/costos/estimacion")
async def obtener_estimacion_costos(
    num_pacientes: Optional[int] = Query(None, description="Número de pacientes (null = usar actual)"),
    frecuencia_seguimiento: int = Query(7, ge=1, le=90),
    citas_mes: int = Query(2, ge=0, le=10),
    mensajes_conversacion: int = Query(6, ge=0, le=50),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Calcula una estimación de costos mensuales

    - **num_pacientes**: Número de pacientes (si no se especifica, usa los actuales)
    - **frecuencia_seguimiento**: Días entre recordatorios de seguimiento
    - **citas_mes**: Citas promedio por paciente al mes
    - **mensajes_conversacion**: Mensajes de conversación promedio por paciente

    Útil para proyecciones y planificación
    """
    try:
        # Si no se especifica, usar pacientes activos actuales
        if num_pacientes is None:
            num_pacientes = db.query(Paciente).filter(
                Paciente.activo == True,
                Paciente.recordatorios_activos == True
            ).count()

        # Usar calculadora de costos
        estimacion = CalculadoraCostos.estimar_costo_mensual(
            num_pacientes=num_pacientes,
            frecuencia_seguimiento=frecuencia_seguimiento,
            citas_por_paciente_mes=citas_mes,
            mensajes_conversacion_mes=mensajes_conversacion
        )

        return {
            "parametros": {
                "num_pacientes": num_pacientes,
                "frecuencia_seguimiento_dias": frecuencia_seguimiento,
                "citas_promedio_mes": citas_mes,
                "mensajes_conversacion_mes": mensajes_conversacion
            },
            "estimacion": estimacion,
            "recomendaciones": [
                {
                    "tipo": "ventana_servicio",
                    "descripcion": "Aprovecha la ventana de servicio de 24h para reducir costos",
                    "ahorro_potencial": "Hasta 60% en mensajes de conversación"
                },
                {
                    "tipo": "frecuencia_optimizada",
                    "descripcion": "Ajusta la frecuencia de seguimiento por paciente según necesidad",
                    "ahorro_potencial": f"${round((estimacion['costo_total_mes'] * 0.2), 2)} si optimizas 20% de los pacientes"
                },
                {
                    "tipo": "notificaciones_selectivas",
                    "descripcion": "Desactiva notificaciones para pacientes inactivos",
                    "ahorro_potencial": "Variable según engagement"
                }
            ]
        }

    except Exception as e:
        logger.error(f"Error al calcular estimación: {e}")
        return {
            "error": str(e),
            "estimacion": {}
        }


@router.get("/costos/por-paciente")
async def obtener_costos_por_paciente(
    dias: int = Query(30, ge=1, le=365),
    limite: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Obtiene el ranking de pacientes por costo de mensajes

    - **dias**: Período a analizar
    - **limite**: Top N pacientes

    Útil para identificar pacientes que requieren más recursos
    """
    try:
        ahora = get_now()
        fecha_inicio = ahora - timedelta(days=dias)

        # Query agrupado por paciente
        resultados = db.query(
            Recordatorio.paciente_id,
            Paciente.nombre,
            func.count(Recordatorio.id).label('total_mensajes'),
            func.sum(Recordatorio.costo_total).label('costo_total')
        ).join(
            Paciente, Recordatorio.paciente_id == Paciente.id
        ).filter(
            Recordatorio.fecha_enviada >= fecha_inicio,
            Recordatorio.estado == 'enviado'
        ).group_by(
            Recordatorio.paciente_id,
            Paciente.nombre
        ).order_by(
            func.sum(Recordatorio.costo_total).desc()
        ).limit(limite).all()

        ranking = []
        for i, row in enumerate(resultados, 1):
            ranking.append({
                "posicion": i,
                "paciente_id": str(row.paciente_id),
                "nombre": row.nombre,
                "total_mensajes": int(row.total_mensajes),
                "costo_total": round(float(row.costo_total or 0), 2),
                "costo_promedio_mensaje": round(float(row.costo_total or 0) / int(row.total_mensajes), 5) if row.total_mensajes > 0 else 0
            })

        return {
            "periodo_dias": dias,
            "top_pacientes": ranking,
            "total_analizados": len(ranking)
        }

    except Exception as e:
        logger.error(f"Error al obtener costos por paciente: {e}")
        return {
            "error": str(e),
            "top_pacientes": []
        }
