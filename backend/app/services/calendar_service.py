from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from app.config import settings
from app.utils.helpers import get_timezone
from app.models import Paciente
from loguru import logger
import pytz


class GoogleCalendarService:
    """
    Servicio para integración con Google Calendar
    Maneja creación, actualización y consulta de eventos
    """

    def __init__(self, credentials_dict: Optional[Dict] = None):
        """
        Inicializa el servicio con credenciales

        Args:
            credentials_dict: Diccionario con las credenciales de Google OAuth
        """
        self.credentials = None
        if credentials_dict:
            self.credentials = Credentials.from_authorized_user_info(credentials_dict)

        self.service = None
        if self.credentials:
            self.service = build('calendar', 'v3', credentials=self.credentials)

    async def crear_evento(
        self,
        titulo: str,
        descripcion: str,
        fecha_inicio: datetime,
        duracion_minutos: int,
        paciente: Optional[Paciente] = None
    ) -> Optional[str]:
        """
        Crea un evento en Google Calendar

        Args:
            titulo: Título del evento
            descripcion: Descripción del evento
            fecha_inicio: Fecha y hora de inicio
            duracion_minutos: Duración en minutos
            paciente: Objeto del paciente (opcional)

        Returns:
            event_id de Google Calendar o None si falla
        """
        if not self.service:
            logger.error("Servicio de Google Calendar no inicializado")
            return None

        try:
            # Calcular fecha de fin
            fecha_fin = fecha_inicio + timedelta(minutes=duracion_minutos)

            # Asegurar que las fechas tengan timezone
            tz = get_timezone()
            if fecha_inicio.tzinfo is None:
                fecha_inicio = tz.localize(fecha_inicio)
            if fecha_fin.tzinfo is None:
                fecha_fin = tz.localize(fecha_fin)

            # Construir evento
            evento = {
                'summary': titulo,
                'description': descripcion,
                'start': {
                    'dateTime': fecha_inicio.isoformat(),
                    'timeZone': settings.TIMEZONE,
                },
                'end': {
                    'dateTime': fecha_fin.isoformat(),
                    'timeZone': settings.TIMEZONE,
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'popup', 'minutes': 24 * 60},  # 24 horas antes
                        {'method': 'popup', 'minutes': 60},  # 1 hora antes
                    ],
                },
            }

            # Agregar información del paciente si está disponible
            if paciente:
                evento['description'] += f"\n\nPaciente: {paciente.nombre}"
                evento['description'] += f"\nTeléfono: {paciente.telefono}"
                if paciente.objetivo:
                    evento['description'] += f"\nObjetivo: {paciente.objetivo}"

            # Crear evento
            event = self.service.events().insert(
                calendarId='primary',
                body=evento
            ).execute()

            logger.info(f"Evento creado en Google Calendar: {event['id']}")

            return event['id']

        except HttpError as e:
            logger.error(f"Error HTTP al crear evento en Google Calendar: {e}")
            return None

        except Exception as e:
            logger.error(f"Error al crear evento en Google Calendar: {e}")
            return None

    async def obtener_horarios_disponibles(
        self,
        fecha_inicio: datetime,
        fecha_fin: datetime,
        duracion_cita: int = 60,
        hora_inicio_laboral: int = 9,
        hora_fin_laboral: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Obtiene los horarios disponibles considerando:
        - Eventos ya programados en Google Calendar
        - Horarios de trabajo del nutriólogo
        - Duración de la cita

        Args:
            fecha_inicio: Fecha de inicio del rango a buscar
            fecha_fin: Fecha de fin del rango
            duracion_cita: Duración de la cita en minutos
            hora_inicio_laboral: Hora de inicio del día laboral
            hora_fin_laboral: Hora de fin del día laboral

        Returns:
            Lista de horarios disponibles
        """
        if not self.service:
            logger.warning("Servicio de Google Calendar no inicializado, retornando horarios por defecto")
            return self._generar_horarios_default(fecha_inicio, fecha_fin, hora_inicio_laboral, hora_fin_laboral)

        try:
            # Asegurar timezone
            tz = get_timezone()
            if fecha_inicio.tzinfo is None:
                fecha_inicio = tz.localize(fecha_inicio)
            if fecha_fin.tzinfo is None:
                fecha_fin = tz.localize(fecha_fin)

            # Obtener eventos existentes
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=fecha_inicio.isoformat(),
                timeMax=fecha_fin.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            eventos = events_result.get('items', [])

            # Generar slots de tiempo disponibles
            horarios_disponibles = []
            current_date = fecha_inicio.date()
            end_date = fecha_fin.date()

            while current_date <= end_date:
                # Saltar fines de semana
                if current_date.weekday() >= 5:  # Sábado=5, Domingo=6
                    current_date += timedelta(days=1)
                    continue

                # Generar slots para este día
                hora_actual = hora_inicio_laboral

                while hora_actual < hora_fin_laboral:
                    slot_inicio = tz.localize(
                        datetime.combine(current_date, datetime.min.time()) + timedelta(hours=hora_actual)
                    )
                    slot_fin = slot_inicio + timedelta(minutes=duracion_cita)

                    # Verificar si el slot está ocupado
                    disponible = True
                    for evento in eventos:
                        evento_inicio = datetime.fromisoformat(evento['start'].get('dateTime', evento['start'].get('date')))
                        evento_fin = datetime.fromisoformat(evento['end'].get('dateTime', evento['end'].get('date')))

                        # Verificar solapamiento
                        if not (slot_fin <= evento_inicio or slot_inicio >= evento_fin):
                            disponible = False
                            break

                    horarios_disponibles.append({
                        'fecha': current_date.isoformat(),
                        'hora': f"{hora_actual:02d}:00",
                        'datetime': slot_inicio.isoformat(),
                        'disponible': disponible,
                        'razon': None if disponible else 'ocupado'
                    })

                    # Incrementar en bloques de 30 minutos
                    hora_actual += 0.5

                current_date += timedelta(days=1)

            return horarios_disponibles

        except Exception as e:
            logger.error(f"Error al obtener horarios disponibles: {e}")
            return self._generar_horarios_default(fecha_inicio, fecha_fin, hora_inicio_laboral, hora_fin_laboral)

    async def actualizar_evento(
        self,
        event_id: str,
        cambios: Dict[str, Any]
    ) -> bool:
        """
        Actualiza un evento existente

        Args:
            event_id: ID del evento en Google Calendar
            cambios: Diccionario con los cambios a aplicar

        Returns:
            True si se actualizó correctamente
        """
        if not self.service:
            logger.error("Servicio de Google Calendar no inicializado")
            return False

        try:
            # Obtener evento actual
            evento = self.service.events().get(
                calendarId='primary',
                eventId=event_id
            ).execute()

            # Aplicar cambios
            evento.update(cambios)

            # Actualizar
            self.service.events().update(
                calendarId='primary',
                eventId=event_id,
                body=evento
            ).execute()

            logger.info(f"Evento actualizado: {event_id}")
            return True

        except Exception as e:
            logger.error(f"Error al actualizar evento {event_id}: {e}")
            return False

    async def cancelar_evento(
        self,
        event_id: str
    ) -> bool:
        """
        Cancela (elimina) un evento

        Args:
            event_id: ID del evento en Google Calendar

        Returns:
            True si se canceló correctamente
        """
        if not self.service:
            logger.error("Servicio de Google Calendar no inicializado")
            return False

        try:
            self.service.events().delete(
                calendarId='primary',
                eventId=event_id
            ).execute()

            logger.info(f"Evento cancelado: {event_id}")
            return True

        except Exception as e:
            logger.error(f"Error al cancelar evento {event_id}: {e}")
            return False

    def _generar_horarios_default(
        self,
        fecha_inicio: datetime,
        fecha_fin: datetime,
        hora_inicio: int,
        hora_fin: int
    ) -> List[Dict[str, Any]]:
        """Genera horarios disponibles sin consultar Google Calendar"""
        horarios = []
        tz = get_timezone()
        current_date = fecha_inicio.date()

        while current_date <= fecha_fin.date():
            if current_date.weekday() < 5:  # Solo días laborales
                for hora in range(hora_inicio, hora_fin):
                    slot_datetime = tz.localize(
                        datetime.combine(current_date, datetime.min.time()) + timedelta(hours=hora)
                    )

                    horarios.append({
                        'fecha': current_date.isoformat(),
                        'hora': f"{hora:02d}:00",
                        'datetime': slot_datetime.isoformat(),
                        'disponible': True,
                        'razon': None
                    })

            current_date += timedelta(days=1)

        return horarios
