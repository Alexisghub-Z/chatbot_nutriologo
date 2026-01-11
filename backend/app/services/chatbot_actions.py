from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from app.models import Paciente, Cita, Usuario
from app.services.calendar_service import GoogleCalendarService
from app.utils.helpers import get_timezone
from loguru import logger


class ChatbotActions:
    """
    Servicio que ejecuta acciones reales basadas en las intenciones detectadas por la IA
    """

    def __init__(self, db: Session, paciente: Paciente):
        self.db = db
        self.paciente = paciente
        self.tz = get_timezone()

    async def ejecutar_accion(
        self,
        intencion: str,
        entidades: Dict[str, Any],
        usuario_nutriologo = None
    ) -> Dict[str, Any]:
        """
        Ejecuta la acción correspondiente según la intención detectada

        Returns:
            Dict con resultado de la acción y mensaje para el paciente
        """

        if intencion == "consulta_disponibilidad":
            return await self._consultar_disponibilidad(entidades, usuario_nutriologo)

        elif intencion == "agendar_cita":
            return await self._agendar_cita(entidades, usuario_nutriologo)

        elif intencion == "reagendar_cita":
            return await self._reagendar_cita(entidades, usuario_nutriologo)

        elif intencion == "cancelar_cita":
            return await self._cancelar_cita(entidades)

        elif intencion == "reporte_progreso":
            return await self._registrar_progreso(entidades)

        else:
            return {
                "accion_ejecutada": False,
                "razon": "Intención no requiere acción automática",
                "datos": None
            }

    async def _consultar_disponibilidad(
        self,
        entidades: Dict[str, Any],
        usuario_nutriologo
    ) -> Dict[str, Any]:
        """Consulta horarios disponibles en Google Calendar"""
        try:
            fecha_solicitada = entidades.get("fecha_mencionada")

            if fecha_solicitada:
                # Consultar disponibilidad para fecha específica
                fecha_inicio = datetime.fromisoformat(fecha_solicitada)
                fecha_inicio = self.tz.localize(fecha_inicio.replace(hour=9, minute=0))
                fecha_fin = fecha_inicio.replace(hour=20, minute=0)
            else:
                # Consultar próximos 3 días laborales
                hoy = datetime.now(self.tz)
                fecha_inicio = hoy.replace(hour=9, minute=0, second=0, microsecond=0)
                fecha_fin = hoy + timedelta(days=3)

            # Obtener credenciales de Google Calendar del nutriólogo
            if usuario_nutriologo and usuario_nutriologo.google_calendar_credentials:
                calendar_service = GoogleCalendarService(usuario_nutriologo.google_calendar_credentials)
                horarios = await calendar_service.obtener_horarios_disponibles(
                    fecha_inicio=fecha_inicio,
                    fecha_fin=fecha_fin,
                    duracion_cita=60
                )

                # Filtrar solo disponibles
                disponibles = [h for h in horarios if h['disponible']][:10]  # Máximo 10 slots

                return {
                    "accion_ejecutada": True,
                    "tipo": "consulta_disponibilidad",
                    "datos": {
                        "horarios_disponibles": disponibles,
                        "total_disponibles": len(disponibles)
                    },
                    "mensaje_adicional": self._formatear_horarios_disponibles(disponibles)
                }
            else:
                # Sin Google Calendar, retornar horarios genéricos
                return {
                    "accion_ejecutada": False,
                    "razon": "Google Calendar no conectado",
                    "mensaje_adicional": "Nuestro horario es de lunes a viernes, 9am-8pm. ¿Qué día prefieres?"
                }

        except Exception as e:
            logger.error(f"Error al consultar disponibilidad: {e}")
            return {
                "accion_ejecutada": False,
                "razon": f"Error: {str(e)}"
            }

    async def _agendar_cita(
        self,
        entidades: Dict[str, Any],
        usuario_nutriologo
    ) -> Dict[str, Any]:
        """Agenda una nueva cita si tiene fecha y hora válidas"""

        # Validar que no sea fin de semana o fecha inválida
        if entidades.get("fecha_invalida"):
            return {
                "accion_ejecutada": False,
                "razon": entidades.get("razon_invalida", "Fecha no válida"),
                "requiere_intervencion": False
            }

        fecha_str = entidades.get("fecha_mencionada")
        hora_str = entidades.get("hora_mencionada")

        if not fecha_str or not hora_str:
            return {
                "accion_ejecutada": False,
                "razon": "Falta fecha u hora",
                "requiere_intervencion": False,
                "mensaje_adicional": "Por favor especifica fecha y hora para agendar tu cita."
            }

        try:
            # Construir datetime completo
            fecha_date = datetime.fromisoformat(fecha_str).date()
            hora_parts = hora_str.split(":")
            hora = int(hora_parts[0])
            minuto = int(hora_parts[1]) if len(hora_parts) > 1 else 0

            fecha_hora = self.tz.localize(
                datetime.combine(fecha_date, datetime.min.time()).replace(hour=hora, minute=minuto)
            )

            # Validar que esté dentro del horario laboral
            if hora < 9 or hora >= 20:
                return {
                    "accion_ejecutada": False,
                    "razon": "Fuera de horario (9am-8pm)",
                    "requiere_intervencion": False
                }

            # Verificar si hay conflictos (con cualquier paciente del sistema)
            conflictos = self.db.query(Cita).filter(
                Cita.estado.in_(['programada', 'confirmada']),
                Cita.fecha_hora >= fecha_hora,
                Cita.fecha_hora < fecha_hora + timedelta(minutes=60)
            ).first()

            if conflictos:
                return {
                    "accion_ejecutada": False,
                    "razon": "Horario ocupado",
                    "requiere_intervencion": False,
                    "mensaje_adicional": "Ese horario ya está ocupado. ¿Te muestro otros disponibles?"
                }

            # Crear la cita (sin nutriologo_id ya que es sistema single-tenant)
            nueva_cita = Cita(
                paciente_id=self.paciente.id,
                fecha_hora=fecha_hora,
                duracion_minutos=60,
                tipo='seguimiento',
                notas='Agendada via WhatsApp',
                estado='programada'
            )

            self.db.add(nueva_cita)
            self.db.commit()
            self.db.refresh(nueva_cita)

            # Sincronizar con Google Calendar
            if usuario_nutriologo.google_calendar_credentials:
                try:
                    calendar_service = GoogleCalendarService(usuario_nutriologo.google_calendar_credentials)
                    event_id = await calendar_service.crear_evento(
                        titulo=f"Cita: {self.paciente.nombre}",
                        descripcion=f"Paciente: {self.paciente.nombre}\nTel: {self.paciente.telefono}",
                        fecha_inicio=fecha_hora,
                        duracion_minutos=60,
                        paciente=self.paciente
                    )

                    if event_id:
                        nueva_cita.google_calendar_event_id = event_id
                        self.db.commit()
                        logger.info(f"Cita {nueva_cita.id} sincronizada con Google Calendar")
                except Exception as e:
                    logger.error(f"Error al sincronizar con Google Calendar: {e}")

            return {
                "accion_ejecutada": True,
                "tipo": "agendar_cita",
                "datos": {
                    "cita_id": str(nueva_cita.id),
                    "fecha_hora": fecha_hora.isoformat(),
                    "fecha_legible": fecha_hora.strftime("%d/%m/%Y a las %H:%M")
                },
                "mensaje_adicional": f"¡Listo! Te agendé para el {fecha_hora.strftime('%d/%m/%Y a las %H:%M')}. Te enviaré recordatorios."
            }

        except Exception as e:
            logger.error(f"Error al agendar cita: {e}")
            self.db.rollback()
            return {
                "accion_ejecutada": False,
                "razon": f"Error al agendar: {str(e)}",
                "requiere_intervencion": True
            }

    async def _reagendar_cita(
        self,
        entidades: Dict[str, Any],
        usuario_nutriologo
    ) -> Dict[str, Any]:
        """Reagenda una cita existente"""

        # Buscar la cita más próxima del paciente
        cita_existente = self.db.query(Cita).filter(
            Cita.paciente_id == self.paciente.id,
            Cita.estado.in_(['programada', 'confirmada']),
            Cita.fecha_hora >= datetime.now(self.tz)
        ).order_by(Cita.fecha_hora).first()

        if not cita_existente:
            return {
                "accion_ejecutada": False,
                "razon": "No hay citas próximas para reagendar",
                "mensaje_adicional": "No encontré citas pendientes. ¿Quieres agendar una nueva?"
            }

        # Primero cancelar la cita existente
        cita_existente.estado = 'cancelada'
        self.db.commit()

        # Luego intentar agendar nueva
        resultado_agenda = await self._agendar_cita(entidades, usuario_nutriologo)

        if resultado_agenda["accion_ejecutada"]:
            # Cancelar en Google Calendar si existe
            if cita_existente.google_calendar_event_id and usuario_nutriologo.google_calendar_credentials:
                try:
                    calendar_service = GoogleCalendarService(usuario_nutriologo.google_calendar_credentials)
                    await calendar_service.cancelar_evento(cita_existente.google_calendar_event_id)
                except Exception as e:
                    logger.error(f"Error al cancelar evento en Google Calendar: {e}")

            return {
                "accion_ejecutada": True,
                "tipo": "reagendar_cita",
                "datos": resultado_agenda.get("datos"),
                "mensaje_adicional": f"Cancelé tu cita anterior y {resultado_agenda.get('mensaje_adicional', '')}"
            }
        else:
            # Restaurar la cita si no se pudo reagendar
            cita_existente.estado = 'programada'
            self.db.commit()
            return resultado_agenda

    async def _cancelar_cita(self, entidades: Dict[str, Any]) -> Dict[str, Any]:
        """Cancela la próxima cita del paciente"""

        cita = self.db.query(Cita).filter(
            Cita.paciente_id == self.paciente.id,
            Cita.estado.in_(['programada', 'confirmada']),
            Cita.fecha_hora >= datetime.now(self.tz)
        ).order_by(Cita.fecha_hora).first()

        if not cita:
            return {
                "accion_ejecutada": False,
                "razon": "No hay citas próximas para cancelar",
                "mensaje_adicional": "No encontré citas pendientes para cancelar."
            }

        cita.estado = 'cancelada'
        self.db.commit()

        # Cancelar en Google Calendar si existe
        nutriologo = self.db.query(Usuario).filter(
            Usuario.id == cita.nutriologo_id
        ).first()

        if cita.google_calendar_event_id and nutriologo and nutriologo.google_calendar_credentials:
            try:
                calendar_service = GoogleCalendarService(nutriologo.google_calendar_credentials)
                await calendar_service.cancelar_evento(cita.google_calendar_event_id)
            except Exception as e:
                logger.error(f"Error al cancelar evento en Google Calendar: {e}")

        return {
            "accion_ejecutada": True,
            "tipo": "cancelar_cita",
            "datos": {
                "cita_id": str(cita.id),
                "fecha_cancelada": cita.fecha_hora.strftime("%d/%m/%Y %H:%M")
            },
            "mensaje_adicional": f"He cancelado tu cita del {cita.fecha_hora.strftime('%d/%m/%Y a las %H:%M')}."
        }

    async def _registrar_progreso(self, entidades: Dict[str, Any]) -> Dict[str, Any]:
        """Registra el progreso reportado por el paciente"""

        peso = entidades.get("peso_mencionado")

        if peso:
            # Actualizar peso del paciente
            self.paciente.peso_actual = peso
            self.paciente.fecha_ultimo_peso = datetime.now(self.tz)
            self.db.commit()

            progreso = None
            if self.paciente.peso_inicial:
                progreso = float(self.paciente.peso_inicial) - float(peso)

            return {
                "accion_ejecutada": True,
                "tipo": "reporte_progreso",
                "datos": {
                    "peso_nuevo": peso,
                    "peso_anterior": self.paciente.peso_inicial,
                    "diferencia": progreso
                },
                "mensaje_adicional": f"Registré tu peso: {peso}kg. " +
                    (f"¡Has perdido {progreso:.1f}kg!" if progreso and progreso > 0 else "")
            }

        return {
            "accion_ejecutada": False,
            "razon": "No se detectó peso en el mensaje"
        }

    def _formatear_horarios_disponibles(self, horarios: list) -> str:
        """Formatea la lista de horarios disponibles para mensaje de WhatsApp en español"""

        if not horarios:
            return "No hay horarios disponibles en este momento. Te contactaré para coordinar."

        # Diccionario de días en español
        dias_es = {
            'Monday': 'Lunes',
            'Tuesday': 'Martes',
            'Wednesday': 'Miércoles',
            'Thursday': 'Jueves',
            'Friday': 'Viernes',
            'Saturday': 'Sábado',
            'Sunday': 'Domingo'
        }

        # Agrupar por fecha
        por_fecha = {}
        for h in horarios[:8]:  # Máximo 8 horarios para no hacer el mensaje muy largo
            fecha = h['fecha']
            if fecha not in por_fecha:
                por_fecha[fecha] = []
            por_fecha[fecha].append(h['hora'])

        # Construir mensaje
        mensaje_partes = []

        for fecha, horas in list(por_fecha.items())[:3]:  # Máximo 3 días
            fecha_obj = datetime.fromisoformat(fecha)

            # Obtener nombre del día en español
            dia_ingles = fecha_obj.strftime("%A")
            dia_espanol = dias_es.get(dia_ingles, dia_ingles)

            # Formato: Lunes 13/01
            fecha_formateada = f"{dia_espanol} {fecha_obj.strftime('%d/%m')}"

            # Limitar a máximo 3 horas por día
            horas_mostrar = horas[:3]
            horas_texto = ", ".join(horas_mostrar)

            mensaje_partes.append(f"📅 {fecha_formateada}: {horas_texto}")

        # Agregar contador si hay más opciones
        total_slots = sum(len(horas) for horas in por_fecha.values())
        slots_mostrados = sum(len(horas[:3]) for horas in list(por_fecha.values())[:3])

        mensaje = "Horarios disponibles:\n\n" + "\n".join(mensaje_partes)

        if total_slots > slots_mostrados:
            mensaje += f"\n\n(Y {total_slots - slots_mostrados} horarios más disponibles)"

        mensaje += "\n\n¿Cuál prefieres? 😊"

        return mensaje
