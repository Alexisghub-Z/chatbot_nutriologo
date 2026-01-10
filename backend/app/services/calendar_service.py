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
            try:
                self.credentials = Credentials.from_authorized_user_info(credentials_dict)
                logger.info("Credenciales de Google Calendar cargadas exitosamente")
            except Exception as e:
                logger.error(f"Error al cargar credenciales de Google: {e}")

        self.service = None
        if self.credentials:
            try:
                self.service = build('calendar', 'v3', credentials=self.credentials)
                logger.info("Servicio de Google Calendar inicializado correctamente")
            except Exception as e:
                logger.error(f"Error al inicializar servicio de Google Calendar: {e}")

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

            logger.info(f"Consultando eventos de Google Calendar desde {fecha_inicio.isoformat()} hasta {fecha_fin.isoformat()}")

            # Obtener eventos existentes
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=fecha_inicio.isoformat(),
                timeMax=fecha_fin.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            eventos = events_result.get('items', [])
            logger.info(f"Se encontraron {len(eventos)} eventos en Google Calendar")

            # Log de eventos para debug
            for evento in eventos:
                inicio = evento['start'].get('dateTime', evento['start'].get('date'))
                fin = evento['end'].get('dateTime', evento['end'].get('date'))
                titulo = evento.get('summary', 'Sin título')
                logger.info(f"  Evento: {titulo} | {inicio} → {fin}")

            # Generar slots de tiempo disponibles
            horarios_disponibles = []
            current_date = fecha_inicio.date()
            end_date = fecha_fin.date()

            while current_date <= end_date:
                logger.debug(f"Procesando fecha: {current_date} (día de semana: {current_date.weekday()})")

                # Saltar fines de semana
                if current_date.weekday() >= 5:  # Sábado=5, Domingo=6
                    logger.debug(f"  Saltando {current_date} (fin de semana)")
                    current_date += timedelta(days=1)
                    continue

                # Generar slots para este día
                hora_actual = hora_inicio_laboral
                logger.debug(f"  Generando slots para {current_date} desde hora {hora_actual}")

                while hora_actual < hora_fin_laboral:
                    slot_inicio = tz.localize(
                        datetime.combine(current_date, datetime.min.time()) + timedelta(hours=hora_actual)
                    )
                    slot_fin = slot_inicio + timedelta(minutes=duracion_cita)

                    # Verificar si el slot está ocupado
                    disponible = True
                    for evento in eventos:
                        evento_inicio_raw = evento['start'].get('dateTime', evento['start'].get('date'))
                        evento_fin_raw = evento['end'].get('dateTime', evento['end'].get('date'))

                        evento_inicio = datetime.fromisoformat(evento_inicio_raw)
                        evento_fin = datetime.fromisoformat(evento_fin_raw)

                        # Debug: Log comparación
                        if current_date == evento_inicio.date():
                            logger.debug(f"Comparando slot {slot_inicio.strftime('%H:%M')}-{slot_fin.strftime('%H:%M')} con evento {evento_inicio.strftime('%H:%M')}-{evento_fin.strftime('%H:%M')}")
                            logger.debug(f"  slot_fin <= evento_inicio? {slot_fin} <= {evento_inicio} = {slot_fin <= evento_inicio}")
                            logger.debug(f"  slot_inicio >= evento_fin? {slot_inicio} >= {evento_fin} = {slot_inicio >= evento_fin}")

                        # Verificar solapamiento
                        if not (slot_fin <= evento_inicio or slot_inicio >= evento_fin):
                            disponible = False
                            logger.info(f"Slot {slot_inicio.strftime('%Y-%m-%d %H:%M')} OCUPADO por evento: {evento.get('summary', 'Sin título')} ({evento_inicio.strftime('%H:%M')}-{evento_fin.strftime('%H:%M')})")
                            break

                    # Formatear hora correctamente (manejar .5 para :30)
                    hora_entera = int(hora_actual)
                    minutos = int((hora_actual - hora_entera) * 60)
                    hora_formateada = f"{hora_entera:02d}:{minutos:02d}"

                    horarios_disponibles.append({
                        'fecha': current_date.isoformat(),
                        'hora': hora_formateada,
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
