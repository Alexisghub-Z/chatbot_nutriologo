from sqlalchemy.orm import Session
from app.models import Paciente, Conversacion, Cita, Usuario
from app.services.ia_service import IAService
from app.services.whatsapp_service import WhatsAppService
from app.services.chatbot_actions import ChatbotActions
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
            # 0. Verificar si ya procesamos este mensaje (evitar duplicados)
            if message_sid:
                mensaje_existente = self.db.query(Conversacion).filter(
                    Conversacion.twilio_message_sid == message_sid
                ).first()

                if mensaje_existente:
                    logger.warning(f"⚠️ Mensaje duplicado detectado: {message_sid}")
                    return {
                        "respuesta_enviada": None,
                        "intencion": "duplicado",
                        "accion_ejecutada": None,
                        "requiere_seguimiento": False
                    }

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

            # 5. Ejecutar acción según intención
            # Obtener el nutriólogo (único usuario del sistema)
            nutriologo = self.db.query(Usuario).first()

            # Crear instancia de ChatbotActions
            actions = ChatbotActions(self.db, paciente)

            # Ejecutar acción si la intención lo requiere
            resultado_accion = await actions.ejecutar_accion(
                intencion=intencion,
                entidades=entidades,
                usuario_nutriologo=nutriologo
            )

            # 6. Generar respuesta
            respuesta = ""
            accion_ejecutada = None

            if resultado_accion.get("accion_ejecutada"):
                # Si se ejecutó una acción, usar el mensaje de la acción
                mensaje_accion = resultado_accion.get("mensaje_adicional", "")
                respuesta = mensaje_accion
                accion_ejecutada = resultado_accion.get("tipo")

            # Si no hay respuesta de acción o es intención conversacional, generar con IA
            if not respuesta or intencion in ["consulta_nutricion", "agradecimiento", "saludo", "otro"]:
                contexto = ""
                if resultado_accion.get("datos"):
                    contexto = f"Datos de la acción: {resultado_accion.get('datos')}"

                respuesta = await self.ia_service.generar_respuesta_chatbot(
                    intencion=intencion,
                    entidades=entidades,
                    paciente=paciente,
                    contexto=contexto
                )

                # Si había mensaje de acción, combinarlo
                if resultado_accion.get("mensaje_adicional"):
                    respuesta = resultado_accion.get("mensaje_adicional")

                if not accion_ejecutada:
                    accion_ejecutada = intencion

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

