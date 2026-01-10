from sqlalchemy.orm import Session
from app.models import Paciente, Conversacion, Cita
from app.services.ia_service import IAService
from app.services.whatsapp_service import WhatsAppService
from app.services.calendar_service import GoogleCalendarService
from app.utils.helpers import get_now, format_telefono
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from loguru import logger


class ChatbotService:
    """
    Orquesta la conversación completa con el paciente
    Coordina IA, WhatsApp y Calendar services
    """

    def __init__(self, db: Session):
        self.db = db
        self.ia_service = IAService()
        self.whatsapp_service = WhatsAppService()

    async def procesar_conversacion(
        self,
        telefono: str,
        mensaje: str,
        message_sid: str
    ) -> Dict[str, Any]:
        """
        Proceso completo de conversación:

        1. Identifica al paciente por teléfono
        2. Guarda mensaje entrante
        3. Obtiene historial reciente
        4. Analiza intención con IA
        5. Ejecuta acción según intención
        6. Genera respuesta
        7. Envía por WhatsApp
        8. Guarda respuesta

        Returns:
            {
                'respuesta_enviada': str,
                'intencion': str,
                'accion_ejecutada': str,
                'requiere_seguimiento': bool
            }
        """
        try:
            # 1. Identificar paciente
            telefono_limpio = format_telefono(telefono)
            paciente = self.db.query(Paciente).filter(
                Paciente.telefono == telefono_limpio
            ).first()

            if not paciente:
                # Paciente no registrado
                respuesta = "Hola! No te tengo registrado en mi sistema. Por favor contacta directamente al consultorio para agendar tu primera cita."
                await self.whatsapp_service.enviar_mensaje(telefono, respuesta)
                return {
                    "respuesta_enviada": respuesta,
                    "intencion": "paciente_no_registrado",
                    "accion_ejecutada": None,
                    "requiere_seguimiento": True
                }

            # 2. Guardar mensaje del paciente
            conversacion_entrada = Conversacion(
                paciente_id=paciente.id,
                telefono=telefono_limpio,
                mensaje=mensaje,
                es_del_paciente=True,
                twilio_message_sid=message_sid
            )
            self.db.add(conversacion_entrada)
            self.db.commit()

            # 3. Obtener historial reciente (últimos 10 mensajes)
            historial = self.db.query(Conversacion).filter(
                Conversacion.paciente_id == paciente.id
            ).order_by(Conversacion.created_at.desc()).limit(10).all()

            # 4. Analizar intención con IA
            analisis = await self.ia_service.analizar_respuesta_paciente(
                paciente=paciente,
                mensaje_recibido=mensaje,
                historial_conversacion=[
                    {"mensaje": c.mensaje, "es_del_paciente": c.es_del_paciente}
                    for c in reversed(historial)
                ]
            )

            intencion = analisis.get("intencion")
            entidades = analisis.get("entidades", {})
            requiere_atencion = analisis.get("requiere_atencion_humana", False)

            # 5 y 6. Ejecutar acción y generar respuesta según intención
            respuesta = ""
            accion_ejecutada = None

            if intencion == "agendar_cita":
                resultado = await self.manejar_agendar_cita(paciente, entidades)
                respuesta = resultado["respuesta"]
                accion_ejecutada = resultado["accion"]

            elif intencion == "reporte_progreso":
                resultado = await self.manejar_reporte_progreso(paciente, entidades)
                respuesta = resultado["respuesta"]
                accion_ejecutada = resultado["accion"]

            elif intencion == "consulta_nutricion":
                respuesta = await self.manejar_consulta_nutricion(paciente, mensaje)
                accion_ejecutada = "consulta_respondida"

            elif intencion == "cancelar_cita":
                resultado = await self.manejar_cancelar_cita(paciente)
                respuesta = resultado["respuesta"]
                accion_ejecutada = resultado["accion"]

            elif intencion == "agradecimiento":
                respuesta = f"¡De nada, {paciente.nombre}! Estoy aquí para ayudarte. ¿Necesitas algo más? 😊"
                accion_ejecutada = "agradecimiento_respondido"

            else:
                # Intención no reconocida o "otro"
                respuesta = await self.ia_service.generar_respuesta_chatbot(
                    intencion=intencion,
                    entidades=entidades,
                    paciente=paciente
                )
                accion_ejecutada = "respuesta_general"

            # 7. Enviar respuesta por WhatsApp
            envio_resultado = await self.whatsapp_service.enviar_mensaje(
                telefono=telefono_limpio,
                mensaje=respuesta,
                paciente_id=str(paciente.id)
            )

            # 8. Guardar respuesta del bot
            conversacion_salida = Conversacion(
                paciente_id=paciente.id,
                telefono=telefono_limpio,
                mensaje=respuesta,
                es_del_paciente=False,
                intencion=intencion,
                entidades=entidades,
                twilio_message_sid=envio_resultado.get("message_sid")
            )
            self.db.add(conversacion_salida)

            # Actualizar intención en el mensaje del paciente
            conversacion_entrada.intencion = intencion
            conversacion_entrada.entidades = entidades

            self.db.commit()

            logger.info(
                f"Conversación procesada - Paciente: {paciente.nombre}, "
                f"Intención: {intencion}, Acción: {accion_ejecutada}"
            )

            return {
                "respuesta_enviada": respuesta,
                "intencion": intencion,
                "accion_ejecutada": accion_ejecutada,
                "requiere_seguimiento": requiere_atencion
            }

        except Exception as e:
            logger.error(f"Error al procesar conversación: {e}")
            # Enviar mensaje de error al paciente
            try:
                await self.whatsapp_service.enviar_mensaje(
                    telefono,
                    "Lo siento, tuve un problema procesando tu mensaje. Un nutriólogo te contactará pronto."
                )
            except:
                pass

            return {
                "respuesta_enviada": None,
                "intencion": "error",
                "accion_ejecutada": None,
                "requiere_seguimiento": True,
                "error": str(e)
            }

    async def manejar_agendar_cita(
        self,
        paciente: Paciente,
        entidades: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Flujo para agendar citas
        """
        # TODO: Implementar lógica completa de agendamiento
        # Por ahora, respuesta básica

        fecha_mencionada = entidades.get("fecha_mencionada")
        hora_mencionada = entidades.get("hora_mencionada")
        numero_opcion = entidades.get("numero_opcion")

        if fecha_mencionada and hora_mencionada:
            # Paciente especificó fecha y hora
            # Aquí iría la lógica para verificar disponibilidad y crear en Calendar
            respuesta = f"Perfecto {paciente.nombre}! Te agendo para el {fecha_mencionada} a las {hora_mencionada}. Te confirmaré por aquí."
            accion = "cita_agendada"

        else:
            # Ofrecer opciones
            # Aquí iría lógica para obtener horarios disponibles de Google Calendar
            respuesta = f"Claro {paciente.nombre}! Tengo estos horarios disponibles:\n1. Martes 14 a las 10:00am\n2. Miércoles 15 a las 4:00pm\n3. Jueves 16 a las 11:00am\n¿Cuál prefieres?"
            accion = "opciones_mostradas"

        return {"respuesta": respuesta, "accion": accion}

    async def manejar_reporte_progreso(
        self,
        paciente: Paciente,
        entidades: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Maneja cuando el paciente reporta su progreso
        """
        peso_mencionado = entidades.get("peso_mencionado")

        if peso_mencionado:
            # Actualizar peso actual
            peso_anterior = paciente.peso_actual
            paciente.peso_actual = peso_mencionado
            self.db.commit()

            # Calcular diferencia
            if peso_anterior:
                diferencia = float(peso_anterior) - peso_mencionado
                if diferencia > 0:
                    respuesta = f"¡Excelente {paciente.nombre}! 🎉 Bajaste {diferencia:.1f}kg. ¡Vas muy bien! ¿Cómo te has sentido?"
                elif diferencia < 0:
                    respuesta = f"Gracias por reportar {paciente.nombre}. Subiste {abs(diferencia):.1f}kg. No te preocupes, revisemos juntos tu plan. ¿Has tenido dificultades?"
                else:
                    respuesta = f"Gracias {paciente.nombre}. Tu peso se mantiene. ¿Cómo te sientes con el plan?"
            else:
                respuesta = f"Gracias {paciente.nombre}! Registré {peso_mencionado}kg. ¿Cómo te has sentido?"

            accion = "peso_actualizado"
        else:
            respuesta = f"Cuéntame {paciente.nombre}, ¿cuál es tu peso actual? Así puedo ayudarte mejor."
            accion = "solicitud_peso"

        return {"respuesta": respuesta, "accion": accion}

    async def manejar_consulta_nutricion(
        self,
        paciente: Paciente,
        pregunta: str
    ) -> str:
        """
        Responde preguntas generales sobre nutrición
        """
        # Usar IA para generar respuesta basada en el plan del paciente
        respuesta = await self.ia_service.generar_respuesta_chatbot(
            intencion="consulta_nutricion",
            entidades={"pregunta": pregunta},
            paciente=paciente,
            contexto=f"Plan del paciente: {paciente.objetivo or 'No especificado'}"
        )

        # Agregar disclaimer
        respuesta += "\n\n*Recuerda que esto es información general. Consulta a tu nutriólogo para detalles específicos."

        return respuesta

    async def manejar_cancelar_cita(
        self,
        paciente: Paciente
    ) -> Dict[str, Any]:
        """
        Maneja cancelación de citas
        """
        # Buscar próxima cita
        proxima_cita = self.db.query(Cita).filter(
            Cita.paciente_id == paciente.id,
            Cita.fecha_hora > get_now(),
            Cita.estado.in_(["confirmada", "pendiente"])
        ).order_by(Cita.fecha_hora).first()

        if proxima_cita:
            # Marcar como cancelada
            proxima_cita.estado = "cancelada"
            self.db.commit()

            # TODO: Cancelar en Google Calendar también

            respuesta = f"Entendido {paciente.nombre}. Cancelé tu cita del {proxima_cita.fecha_hora.strftime('%d/%m a las %H:%M')}. ¿Quieres reagendar?"
            accion = "cita_cancelada"
        else:
            respuesta = f"{paciente.nombre}, no veo citas próximas agendadas. ¿Quieres agendar una nueva?"
            accion = "sin_citas_para_cancelar"

        return {"respuesta": respuesta, "accion": accion}
