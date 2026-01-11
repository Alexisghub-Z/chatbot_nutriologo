"""
Tareas programadas del scheduler
"""
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List
from app.models import Paciente, Cita, Recordatorio, Conversacion, Usuario
from app.services.ia_service import IAService
from app.services.whatsapp_service import WhatsAppService
from app.utils.helpers import get_timezone, get_now
from app.utils.costos import CalculadoraCostos
from loguru import logger


async def enviar_recordatorios_citas(db: Session):
    """
    Envía recordatorios de citas programadas para las próximas 24 horas
    """
    try:
        tz = get_timezone()
        ahora = get_now()
        ventana_24h = ahora + timedelta(hours=24)

        # Buscar citas en las próximas 24 horas que no tengan recordatorio enviado
        citas = db.query(Cita).filter(
            Cita.fecha_hora >= ahora,
            Cita.fecha_hora <= ventana_24h,
            Cita.estado.in_(['programada', 'confirmada']),
            Cita.recordatorio_24h_enviado == False
        ).all()

        if not citas:
            logger.info("📅 No hay citas para recordar en las próximas 24 horas")
            return

        logger.info(f"📅 Enviando recordatorios para {len(citas)} citas")

        ia_service = IAService()
        whatsapp_service = WhatsAppService()

        for cita in citas:
            try:
                paciente = db.query(Paciente).filter(Paciente.id == cita.paciente_id).first()
                if not paciente or not paciente.recordatorios_activos:
                    continue

                # Generar mensaje personalizado
                contexto = {
                    'hora_cita': cita.fecha_hora.strftime('%H:%M'),
                    'fecha_cita': cita.fecha_hora.strftime('%d/%m/%Y')
                }

                mensaje = await ia_service.generar_mensaje_recordatorio(
                    paciente=paciente,
                    tipo_recordatorio='cita_24h',
                    contexto_adicional=contexto
                )

                # Enviar por WhatsApp
                resultado = await whatsapp_service.enviar_mensaje(
                    telefono=paciente.telefono,
                    mensaje=mensaje,
                    paciente_id=str(paciente.id)
                )

                if resultado.get('success'):
                    # Marcar como enviado
                    cita.recordatorio_24h_enviado = True
                    db.commit()

                    # Calcular costos
                    costos = CalculadoraCostos.calcular_costo_mensaje('cita_24h', False)

                    # Registrar en tabla de recordatorios
                    recordatorio = Recordatorio(
                        paciente_id=paciente.id,
                        tipo='cita_24h',
                        fecha_programada=ahora,
                        fecha_enviada=ahora,
                        mensaje=mensaje,
                        estado='enviado',
                        twilio_message_sid=resultado.get('message_sid'),
                        costo_twilio=costos['costo_twilio'],
                        costo_meta=costos['costo_meta'],
                        costo_total=costos['costo_total'],
                        en_ventana_servicio=costos['en_ventana_servicio']
                    )
                    db.add(recordatorio)
                    db.commit()

                    logger.info(f"✅ Recordatorio enviado a {paciente.nombre} para cita del {cita.fecha_hora}")
                else:
                    logger.error(f"❌ Error al enviar recordatorio a {paciente.nombre}")

            except Exception as e:
                logger.error(f"❌ Error procesando cita {cita.id}: {e}")
                continue

    except Exception as e:
        logger.error(f"❌ Error en enviar_recordatorios_citas: {e}")


async def enviar_recordatorios_seguimiento(db: Session):
    """
    Envía recordatorios de seguimiento a pacientes según su frecuencia configurada
    """
    try:
        ahora = get_now()

        # Buscar pacientes que necesitan seguimiento
        pacientes = db.query(Paciente).filter(
            Paciente.activo == True,
            Paciente.recordatorios_activos == True,
            Paciente.fecha_ultima_consulta.isnot(None)
        ).all()

        if not pacientes:
            logger.info("👥 No hay pacientes para seguimiento")
            return

        ia_service = IAService()
        whatsapp_service = WhatsAppService()
        enviados = 0

        for paciente in pacientes:
            try:
                # Calcular días desde última consulta
                dias_desde_consulta = (ahora.date() - paciente.fecha_ultima_consulta.date()).days
                frecuencia = paciente.frecuencia_seguimiento or 15

                # Verificar si ya pasó el tiempo de seguimiento
                if dias_desde_consulta < frecuencia:
                    continue

                # Verificar que no se haya enviado recordatorio recientemente
                ultimo_recordatorio = db.query(Recordatorio).filter(
                    Recordatorio.paciente_id == paciente.id,
                    Recordatorio.tipo == 'seguimiento',
                    Recordatorio.fecha_enviada >= ahora - timedelta(days=frecuencia)
                ).first()

                if ultimo_recordatorio:
                    continue

                # Generar mensaje personalizado
                mensaje = await ia_service.generar_mensaje_recordatorio(
                    paciente=paciente,
                    tipo_recordatorio='consulta'
                )

                # Enviar por WhatsApp
                resultado = await whatsapp_service.enviar_mensaje(
                    telefono=paciente.telefono,
                    mensaje=mensaje,
                    paciente_id=str(paciente.id)
                )

                if resultado.get('success'):
                    # Calcular costos
                    costos = CalculadoraCostos.calcular_costo_mensaje('seguimiento', False)

                    # Registrar recordatorio
                    recordatorio = Recordatorio(
                        paciente_id=paciente.id,
                        tipo='seguimiento',
                        fecha_programada=ahora,
                        fecha_enviada=ahora,
                        mensaje=mensaje,
                        estado='enviado',
                        twilio_message_sid=resultado.get('message_sid'),
                        costo_twilio=costos['costo_twilio'],
                        costo_meta=costos['costo_meta'],
                        costo_total=costos['costo_total'],
                        en_ventana_servicio=costos['en_ventana_servicio']
                    )
                    db.add(recordatorio)
                    db.commit()

                    enviados += 1
                    logger.info(f"✅ Recordatorio de seguimiento enviado a {paciente.nombre}")

            except Exception as e:
                logger.error(f"❌ Error procesando paciente {paciente.id}: {e}")
                continue

        logger.info(f"👥 Recordatorios de seguimiento enviados: {enviados}")

    except Exception as e:
        logger.error(f"❌ Error en enviar_recordatorios_seguimiento: {e}")


async def enviar_checkins_semanales(db: Session):
    """
    Envía check-ins semanales (lunes a las 9am)
    """
    try:
        ahora = get_now()

        # Solo ejecutar los lunes entre 9am y 10am
        if ahora.weekday() != 0 or ahora.hour != 9:
            return

        logger.info("📊 Enviando check-ins semanales")

        # Buscar pacientes activos
        pacientes = db.query(Paciente).filter(
            Paciente.activo == True,
            Paciente.recordatorios_activos == True
        ).all()

        ia_service = IAService()
        whatsapp_service = WhatsAppService()
        enviados = 0

        for paciente in pacientes:
            try:
                # Verificar que no se haya enviado checkin esta semana
                inicio_semana = ahora - timedelta(days=ahora.weekday())
                checkin_esta_semana = db.query(Recordatorio).filter(
                    Recordatorio.paciente_id == paciente.id,
                    Recordatorio.tipo == 'checkin',
                    Recordatorio.fecha_enviada >= inicio_semana
                ).first()

                if checkin_esta_semana:
                    continue

                # Generar mensaje personalizado
                mensaje = await ia_service.generar_mensaje_recordatorio(
                    paciente=paciente,
                    tipo_recordatorio='checkin'
                )

                # Enviar por WhatsApp
                resultado = await whatsapp_service.enviar_mensaje(
                    telefono=paciente.telefono,
                    mensaje=mensaje,
                    paciente_id=str(paciente.id)
                )

                if resultado.get('success'):
                    # Calcular costos
                    costos = CalculadoraCostos.calcular_costo_mensaje('checkin', False)

                    # Registrar recordatorio
                    recordatorio = Recordatorio(
                        paciente_id=paciente.id,
                        tipo='checkin',
                        fecha_programada=ahora,
                        fecha_enviada=ahora,
                        mensaje=mensaje,
                        estado='enviado',
                        twilio_message_sid=resultado.get('message_sid'),
                        costo_twilio=costos['costo_twilio'],
                        costo_meta=costos['costo_meta'],
                        costo_total=costos['costo_total'],
                        en_ventana_servicio=costos['en_ventana_servicio']
                    )
                    db.add(recordatorio)
                    db.commit()

                    enviados += 1
                    logger.info(f"✅ Check-in enviado a {paciente.nombre}")

            except Exception as e:
                logger.error(f"❌ Error procesando paciente {paciente.id}: {e}")
                continue

        logger.info(f"📊 Check-ins semanales enviados: {enviados}")

    except Exception as e:
        logger.error(f"❌ Error en enviar_checkins_semanales: {e}")


async def procesar_respuestas_pendientes(db: Session):
    """
    Procesa conversaciones que requieren atención humana
    y envía notificaciones al nutriólogo
    """
    try:
        # Buscar conversaciones del último día que requieran atención
        ahora = get_now()
        hace_24h = ahora - timedelta(hours=24)

        conversaciones = db.query(Conversacion).filter(
            Conversacion.created_at >= hace_24h,
            Conversacion.es_del_paciente == True,
            Conversacion.intencion.in_(['solicitud_humano', 'problema_seguimiento'])
        ).all()

        if not conversaciones:
            return

        # Agrupar por paciente
        pacientes_atencion = {}
        for conv in conversaciones:
            if conv.paciente_id not in pacientes_atencion:
                pacientes_atencion[conv.paciente_id] = []
            pacientes_atencion[conv.paciente_id].append(conv)

        logger.info(f"⚠️ {len(pacientes_atencion)} pacientes requieren atención humana")

        # Aquí podrías enviar email/notificación al nutriólogo
        # Por ahora solo logueamos
        for paciente_id, convs in pacientes_atencion.items():
            paciente = db.query(Paciente).filter(Paciente.id == paciente_id).first()
            if paciente:
                logger.warning(
                    f"⚠️ {paciente.nombre} ({paciente.telefono}) requiere atención - "
                    f"{len(convs)} mensajes pendientes"
                )

    except Exception as e:
        logger.error(f"❌ Error en procesar_respuestas_pendientes: {e}")
