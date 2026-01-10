from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2.credentials import Credentials
from app.config import settings
from app.database import get_db
from app.models import Usuario
from app.utils.auth import get_current_user
from loguru import logger
import json
import os

router = APIRouter()

# Configuración de OAuth de Google
SCOPES = ['https://www.googleapis.com/auth/calendar']

def get_google_flow():
    """Crea el flow de OAuth de Google"""
    client_config = {
        "web": {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [settings.GOOGLE_REDIRECT_URI]
        }
    }

    flow = Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=settings.GOOGLE_REDIRECT_URI
    )

    return flow


@router.get("/login")
async def google_login(
    current_user: Usuario = Depends(get_current_user)
):
    """
    Inicia el flujo de autenticación con Google Calendar
    Redirige al usuario a la página de autorización de Google
    """
    try:
        flow = get_google_flow()

        # Generar URL de autorización
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'  # Fuerza a mostrar pantalla de consentimiento
        )

        logger.info(f"Usuario {current_user.id} iniciando OAuth con Google")

        # En producción, guardarías el state en sesión/redis para validarlo después
        return {
            "authorization_url": authorization_url,
            "state": state,
            "message": "Abre esta URL en tu navegador para autorizar acceso a Google Calendar"
        }

    except Exception as e:
        logger.error(f"Error al iniciar OAuth con Google: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/callback")
async def google_callback(
    code: str,
    state: str,
    db: Session = Depends(get_db)
):
    """
    Callback de Google después de la autorización
    Guarda las credenciales del usuario
    """
    try:
        flow = get_google_flow()

        # Intercambiar código por tokens
        flow.fetch_token(code=code)

        # Obtener credenciales
        credentials = flow.credentials

        # Convertir a diccionario para guardar
        creds_dict = {
            'token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_uri': credentials.token_uri,
            'client_id': credentials.client_id,
            'client_secret': credentials.client_secret,
            'scopes': credentials.scopes
        }

        logger.info(f"Credenciales de Google Calendar obtenidas exitosamente")

        # NOTA: Aquí deberías guardar las credenciales en la base de datos
        # Por ahora las retorno para que las guardes manualmente
        # En producción, las guardarías encriptadas en la tabla usuarios

        return {
            "message": "¡Autorización exitosa!",
            "credentials": creds_dict,
            "next_steps": "Guarda estas credenciales de forma segura. Se usarán para acceder a tu Google Calendar."
        }

    except Exception as e:
        logger.error(f"Error en callback de Google: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def google_calendar_status(
    current_user: Usuario = Depends(get_current_user)
):
    """
    Verifica si el usuario tiene Google Calendar conectado
    """
    # Aquí verificarías si el usuario tiene credenciales guardadas
    # Por ahora retorno un placeholder

    return {
        "connected": False,
        "message": "Google Calendar no está conectado. Usa /api/google/login para conectar."
    }


@router.post("/disconnect")
async def google_disconnect(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Desconecta Google Calendar del usuario actual
    """
    try:
        # Aquí eliminarías las credenciales guardadas en la BD
        logger.info(f"Usuario {current_user.id} desconectó Google Calendar")

        return {"message": "Google Calendar desconectado exitosamente"}

    except Exception as e:
        logger.error(f"Error al desconectar Google Calendar: {e}")
        raise HTTPException(status_code=500, detail=str(e))
