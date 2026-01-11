"""Webhooks para recibir mensajes de Twilio WhatsApp"""
from fastapi import APIRouter, Request, Response, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.chatbot_service import ChatbotService
from loguru import logger
from twilio.twiml.messaging_response import MessagingResponse

router = APIRouter()


@router.post("/twilio")
async def twilio_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Webhook para recibir mensajes de WhatsApp vía Twilio
    """
    try:
        # Parsear datos del formulario de Twilio
        form_data = await request.form()

        # Extraer información del mensaje
        from_number = form_data.get('From', '')  # Ej: whatsapp:+5215512345678
        message_body = form_data.get('Body', '')
        message_sid = form_data.get('MessageSid', '')

        logger.info(f"📱 Mensaje recibido de {from_number}: {message_body}")

        # Limpiar número (quitar 'whatsapp:')
        telefono = from_number.replace('whatsapp:', '')

        # Procesar con el chatbot
        chatbot = ChatbotService(db)
        resultado = await chatbot.procesar_conversacion(
            telefono=telefono,
            mensaje=message_body,
            message_sid=message_sid
        )

        logger.info(f"✅ Conversación procesada - Intención: {resultado.get('intencion')}, Acción: {resultado.get('accion_ejecutada')}")

        # El chatbot ya envió la respuesta por WhatsApp internamente
        # Solo retornamos TwiML vacío (200 OK)
        twiml_response = MessagingResponse()

        # Retornar TwiML response vacío
        return Response(
            content=str(twiml_response),
            media_type="application/xml"
        )

    except Exception as e:
        logger.error(f"❌ Error en webhook de Twilio: {e}")

        # Respuesta de error
        twiml_response = MessagingResponse()
        twiml_response.message("Lo siento, hubo un error procesando tu mensaje. Intenta de nuevo.")

        return Response(
            content=str(twiml_response),
            media_type="application/xml"
        )


@router.get("/twilio")
async def twilio_webhook_get():
    """
    Endpoint GET para verificar que el webhook está funcionando
    """
    return {
        "status": "active",
        "message": "Webhook de Twilio WhatsApp funcionando correctamente"
    }
