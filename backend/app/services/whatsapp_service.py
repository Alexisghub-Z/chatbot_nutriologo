from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from app.config import settings
from app.utils.helpers import format_telefono
from typing import Optional, Dict, Any
from loguru import logger


class WhatsAppService:
    """
    Servicio para integración con WhatsApp vía Twilio
    Maneja envío y recepción de mensajes
    """

    def __init__(self):
        self.client = Client(
            settings.TWILIO_ACCOUNT_SID,
            settings.TWILIO_AUTH_TOKEN
        )
        self.from_number = f"whatsapp:{settings.TWILIO_WHATSAPP_NUMBER}"

    async def enviar_mensaje(
        self,
        telefono: str,
        mensaje: str,
        paciente_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Envía un mensaje de WhatsApp

        Args:
            telefono: Número de teléfono del destinatario
            mensaje: Contenido del mensaje
            paciente_id: ID del paciente (opcional, para logging)

        Returns:
            {
                'message_sid': 'SM...',
                'status': 'queued',
                'error': None
            }
        """
        try:
            # Formatear número para WhatsApp
            to_number = f"whatsapp:{format_telefono(telefono)}"

            logger.info(f"🔧 Intentando enviar mensaje:")
            logger.info(f"   From: {self.from_number}")
            logger.info(f"   To: {to_number}")
            logger.info(f"   Body: {mensaje[:50]}...")

            # Enviar mensaje
            message = self.client.messages.create(
                from_=self.from_number,
                body=mensaje,
                to=to_number
            )

            logger.info(
                f"Mensaje enviado a {telefono} "
                f"{f'(paciente: {paciente_id})' if paciente_id else ''} "
                f"- SID: {message.sid}"
            )

            return {
                "message_sid": message.sid,
                "status": message.status,
                "error": None,
                "success": True
            }

        except TwilioRestException as e:
            logger.error(f"Error de Twilio al enviar mensaje a {telefono}: {e.msg}")
            return {
                "message_sid": None,
                "status": "failed",
                "error": e.msg,
                "success": False
            }

        except Exception as e:
            logger.error(f"Error al enviar mensaje a {telefono}: {e}")
            return {
                "message_sid": None,
                "status": "failed",
                "error": str(e),
                "success": False
            }

    async def enviar_mensaje_con_media(
        self,
        telefono: str,
        mensaje: str,
        media_url: str,
        paciente_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Envía un mensaje de WhatsApp con imagen u otro media

        Args:
            telefono: Número de teléfono del destinatario
            mensaje: Contenido del mensaje
            media_url: URL del archivo multimedia
            paciente_id: ID del paciente (opcional)

        Returns:
            Dict con resultado del envío
        """
        try:
            to_number = f"whatsapp:{format_telefono(telefono)}"

            message = self.client.messages.create(
                from_=self.from_number,
                body=mensaje,
                media_url=[media_url],
                to=to_number
            )

            logger.info(
                f"Mensaje con media enviado a {telefono} "
                f"{f'(paciente: {paciente_id})' if paciente_id else ''} "
                f"- SID: {message.sid}"
            )

            return {
                "message_sid": message.sid,
                "status": message.status,
                "error": None,
                "success": True
            }

        except Exception as e:
            logger.error(f"Error al enviar mensaje con media a {telefono}: {e}")
            return {
                "message_sid": None,
                "status": "failed",
                "error": str(e),
                "success": False
            }

    async def verificar_estado_mensaje(self, message_sid: str) -> Optional[str]:
        """
        Verifica el estado de un mensaje enviado

        Args:
            message_sid: ID del mensaje de Twilio

        Returns:
            Estado del mensaje: 'queued', 'sent', 'delivered', 'read', 'failed', etc.
        """
        try:
            message = self.client.messages(message_sid).fetch()
            return message.status

        except Exception as e:
            logger.error(f"Error al verificar estado del mensaje {message_sid}: {e}")
            return None

    def validar_webhook_twilio(self, signature: str, url: str, params: Dict) -> bool:
        """
        Valida que una petición de webhook venga realmente de Twilio

        Args:
            signature: Firma X-Twilio-Signature del header
            url: URL completa del webhook
            params: Parámetros del request

        Returns:
            True si la firma es válida
        """
        from twilio.request_validator import RequestValidator

        validator = RequestValidator(settings.TWILIO_AUTH_TOKEN)
        return validator.validate(url, params, signature)

    async def procesar_mensaje_entrante(
        self,
        from_number: str,
        body: str,
        message_sid: str
    ) -> Dict[str, Any]:
        """
        Procesa un mensaje recibido desde el webhook de Twilio

        Esta función se llama desde el endpoint del webhook.
        La lógica completa de respuesta está en chatbot_service.py

        Args:
            from_number: Número del remitente (formato: whatsapp:+...)
            body: Contenido del mensaje
            message_sid: ID único del mensaje de Twilio

        Returns:
            Información del mensaje procesado
        """
        # Limpiar el número (remover "whatsapp:")
        telefono = from_number.replace("whatsapp:", "")

        logger.info(f"Mensaje recibido de {telefono}: {body[:50]}... (SID: {message_sid})")

        return {
            "telefono": telefono,
            "mensaje": body,
            "message_sid": message_sid,
            "procesado": True
        }

    async def enviar_mensaje_plantilla(
        self,
        telefono: str,
        tipo_plantilla: str,
        variables: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Envía un mensaje usando una plantilla predefinida

        Args:
            telefono: Número de teléfono
            tipo_plantilla: Tipo de plantilla a usar
            variables: Variables para reemplazar en la plantilla

        Returns:
            Resultado del envío
        """
        plantillas = {
            "confirmacion_cita": "Hola {nombre}! Tu cita está confirmada para el {fecha} a las {hora}. ¿Nos vemos? 📅",
            "recordatorio_cita": "{nombre}, te recordamos tu cita de mañana a las {hora}. ¿Confirmas tu asistencia?",
            "bienvenida": "Hola {nombre}! Bienvenido/a al sistema de seguimiento nutricional. Estoy aquí para ayudarte. ¿En qué puedo asistirte? 😊",
        }

        plantilla = plantillas.get(tipo_plantilla)
        if not plantilla:
            logger.error(f"Plantilla no encontrada: {tipo_plantilla}")
            return {"success": False, "error": "Plantilla no encontrada"}

        # Reemplazar variables
        mensaje = plantilla.format(**variables)

        return await self.enviar_mensaje(telefono, mensaje)
