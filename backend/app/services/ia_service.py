from openai import OpenAI
from app.config import settings
from app.models import Paciente
from app.utils.helpers import dias_desde
from typing import Optional, Dict, Any, List
import json
from loguru import logger


class IAService:
    """
    Servicio para integracion con OpenAI GPT-4o-mini
    """

    def __init__(self):
        self.client = OpenAI(api_key=settings.ANTHROPIC_API_KEY)
        self.model = "gpt-4o-mini"

    async def generar_mensaje_recordatorio(
        self,
        paciente: Paciente,
        tipo_recordatorio: str,
        contexto_adicional: Optional[Dict[str, Any]] = None
    ) -> str:
        """Genera un mensaje personalizado usando GPT-4o-mini"""
        dias_sin_consulta = dias_desde(paciente.fecha_ultima_consulta) if paciente.fecha_ultima_consulta else None
        progreso_peso = None
        if paciente.peso_inicial and paciente.peso_actual:
            progreso_peso = float(paciente.peso_inicial) - float(paciente.peso_actual)

        prompt = self._get_prompt_recordatorio(
            tipo_recordatorio,
            paciente,
            dias_sin_consulta,
            progreso_peso,
            contexto_adicional
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.7,
            )

            mensaje = response.choices[0].message.content.strip()
            logger.info(f"Mensaje generado para paciente {paciente.id}: tipo={tipo_recordatorio}")
            return mensaje

        except Exception as e:
            logger.error(f"Error al generar mensaje con IA: {e}")
            return self._get_mensaje_fallback(tipo_recordatorio, paciente)

    async def analizar_respuesta_paciente(
        self,
        paciente: Paciente,
        mensaje_recibido: str,
        historial_conversacion: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """Analiza el mensaje del paciente y determina la intencion"""

        from datetime import datetime
        import pytz
        tz = pytz.timezone(settings.TIMEZONE)
        hoy = datetime.now(tz)

        prompt = f"""Eres un asistente de análisis de intenciones para un consultorio de nutrición. Analiza el siguiente mensaje con MUCHA ATENCIÓN.

FECHA Y HORA ACTUAL: {hoy.strftime('%Y-%m-%d %H:%M')} ({hoy.strftime('%A')})
DÍAS LABORALES: Lunes a Viernes
HORARIO DE ATENCIÓN: 9:00 AM - 8:00 PM

Mensaje del paciente: "{mensaje_recibido}"

Contexto del paciente:
- Nombre: {paciente.nombre}
- Objetivo: {paciente.objetivo or 'No especificado'}
- Peso actual: {paciente.peso_actual or 'No registrado'}kg
- Peso meta: {paciente.peso_meta or 'No especificado'}kg

INSTRUCCIONES IMPORTANTES:

1. INTENCIONES POSIBLES:
   - "solicitud_humano": Si pide hablar con una persona, doctor, nutriólogo, "alguien real", se queja del bot, etc.
   - "agendar_cita": Quiere agendar/programar una cita
   - "reagendar_cita": Quiere cambiar una cita existente
   - "cancelar_cita": Quiere cancelar una cita
   - "reporte_progreso": Reporta peso, medidas, avances, cómo se siente
   - "consulta_nutricion": Pregunta sobre alimentos, dietas, nutrición
   - "problema_seguimiento": Reporta dificultades, tentaciones, antojos
   - "consulta_disponibilidad": Pregunta qué días u horas hay disponibles
   - "agradecimiento": Solo agradece
   - "saludo": Solo saluda
   - "otro": No encaja en ninguna categoría

2. DETECCIÓN DE FECHAS:
   - Si menciona un día de la semana (lunes, martes, etc.), calcula la fecha YYYY-MM-DD
   - Si menciona "mañana", "pasado mañana", calcula la fecha
   - Si menciona "domingo" o "sábado", marca como fecha_invalida: true (NO son días laborales)
   - Si menciona fecha pasada, marca como fecha_invalida: true

3. REQUIERE ATENCIÓN HUMANA (true) SI:
   - Pide hablar con humano explícitamente
   - Está molesto o frustrado (sentimiento muy negativo)
   - Reporta problema médico serio
   - Menciona cancelar tratamiento o darse de baja
   - La confianza es menor a 0.6

Responde ÚNICAMENTE con un JSON en este formato:
{{
    "intencion": "una de las intenciones listadas arriba",
    "confianza": 0.0-1.0,
    "entidades": {{
        "fecha_mencionada": "YYYY-MM-DD" o null,
        "fecha_invalida": true | false,
        "razon_invalida": "fin de semana" | "fecha pasada" | "fuera de horario" o null,
        "hora_mencionada": "HH:MM" o null,
        "peso_mencionado": float o null,
        "sintomas": ["lista", "de", "sintomas"] o [],
        "sentimiento": "muy_positivo" | "positivo" | "neutral" | "negativo" | "muy_negativo",
        "urgencia": "baja" | "media" | "alta",
        "numero_opcion": int o null
    }},
    "requiere_atencion_humana": true | false,
    "razon": "explicación breve y específica de por qué detectaste esta intención"
}}

No incluyas nada más que el JSON."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Eres un asistente que analiza mensajes y responde solo con JSON valido."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            resultado_text = response.choices[0].message.content.strip()
            resultado = json.loads(resultado_text)
            logger.info(f"Analisis de intencion para paciente {paciente.id}: {resultado['intencion']}")
            return resultado

        except Exception as e:
            logger.error(f"Error al analizar respuesta con IA: {e}")
            return {
                "intencion": "otro",
                "confianza": 0.3,
                "entidades": {},
                "requiere_atencion_humana": True,
                "razon": f"Error en analisis automatico: {str(e)}"
            }

    async def generar_respuesta_chatbot(
        self,
        intencion: str,
        entidades: Dict[str, Any],
        paciente: Paciente,
        contexto: Optional[str] = None
    ) -> str:
        """Genera respuesta del chatbot segun la intencion detectada"""

        from datetime import datetime
        import pytz
        tz = pytz.timezone(settings.TIMEZONE)
        hoy = datetime.now(tz)

        # Construir instrucciones especiales según la intención
        instrucciones_especiales = ""

        if intencion == "solicitud_humano":
            instrucciones_especiales = """
INSTRUCCIÓN CRÍTICA: El paciente pide hablar con un humano.
- Confirma que entendiste su solicitud
- Informa que notificarás al nutriólogo
- NO intentes resolver el problema tú mismo
- Sé empático y profesional"""

        elif intencion == "agendar_cita":
            fecha_invalida = entidades.get("fecha_invalida", False)
            razon = entidades.get("razon_invalida", "")

            if fecha_invalida:
                instrucciones_especiales = f"""
INSTRUCCIÓN CRÍTICA: La fecha solicitada es INVÁLIDA ({razon}).
- Explica amablemente por qué no es posible (fin de semana, fecha pasada, etc.)
- Sugiere días laborales alternativos (lunes a viernes)
- NO confirmes ninguna cita
- NO inventes fechas"""
            else:
                instrucciones_especiales = """
INSTRUCCIÓN: El paciente quiere agendar.
- NO confirmes ninguna cita (tú NO tienes acceso al calendario)
- Pide que especifique fecha y hora si no lo hizo
- Explica que verificarás disponibilidad
- Menciona horario de atención: 9:00 AM - 8:00 PM, lunes a viernes"""

        elif intencion == "reporte_progreso":
            peso = entidades.get("peso_mencionado")
            if peso:
                instrucciones_especiales = f"""
INSTRUCCIÓN: El paciente reportó peso: {peso}kg
- Felicítalo por reportar su progreso
- Si es menor que su peso actual ({paciente.peso_actual}kg), celebra el logro
- Motívalo a continuar
- Recuérdale su meta: {paciente.peso_meta}kg"""

        elif intencion == "consulta_disponibilidad":
            instrucciones_especiales = """
INSTRUCCIÓN: Pregunta por disponibilidad.
- Menciona horario general: 9:00 AM - 8:00 PM, lunes a viernes
- Pide que sugiera fecha preferida
- Explica que verificarás huecos disponibles"""

        prompt = f"""Eres un asistente de nutrición profesional, empático e INTELIGENTE.

FECHA Y HORA ACTUAL: {hoy.strftime('%Y-%m-%d %H:%M')} ({hoy.strftime('%A')})

Contexto del paciente:
- Nombre: {paciente.nombre}
- Objetivo: {paciente.objetivo or 'No especificado'}
- Peso actual: {paciente.peso_actual or 'No registrado'}kg
- Meta: {paciente.peso_meta or 'No especificado'}kg

Intención detectada: {intencion}
Información extraída: {json.dumps(entidades, ensure_ascii=False)}
{contexto or ''}

{instrucciones_especiales}

REGLAS IMPORTANTES:
- NUNCA confirmes acciones que NO puedes hacer (agendar citas, registrar datos, etc.)
- NUNCA inventes información (fechas confirmadas, horarios disponibles, etc.)
- Sé honesto sobre tus limitaciones como asistente automático
- Si no tienes información, pide que el nutriólogo contacte al paciente
- Máximo 200 caracteres
- Usa máximo 1 emoji apropiado
- Tono amigable pero profesional

Genera la respuesta en español:"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Eres un asistente de nutricion empatico y profesional."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.7,
            )

            mensaje = response.choices[0].message.content.strip()
            logger.info(f"Respuesta generada para paciente {paciente.id}")
            return mensaje

        except Exception as e:
            logger.error(f"Error al generar respuesta con IA: {e}")
            return f"Hola {paciente.nombre}, recibi tu mensaje. Un momento por favor."

    async def extraer_datos_mensaje(
        self,
        mensaje: str,
        tipo_datos: str
    ) -> Dict[str, Any]:
        """Extrae datos estructurados de mensajes en lenguaje natural"""
        prompts = {
            "peso": "Extrae el peso mencionado (en kg). Responde solo con el numero o null.",
            "fecha": "Extrae la fecha mencionada. Responde en formato YYYY-MM-DD o null.",
            "sintomas": "Extrae los sintomas mencionados. Responde con un array JSON de strings.",
            "medidas": "Extrae las medidas mencionadas (cintura, cadera, etc). Responde con un objeto JSON."
        }

        prompt = f"""Mensaje: "{mensaje}"

{prompts.get(tipo_datos, 'Extrae la informacion relevante')}

Responde solo con el dato extraido en formato JSON."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
                temperature=0.1,
            )

            resultado = response.choices[0].message.content.strip()
            return {"tipo": tipo_datos, "valor": json.loads(resultado)}

        except Exception as e:
            logger.error(f"Error al extraer datos con IA: {e}")
            return {"tipo": tipo_datos, "valor": None, "error": str(e)}

    def _get_prompt_recordatorio(
        self,
        tipo: str,
        paciente: Paciente,
        dias_sin_consulta: Optional[int],
        progreso_peso: Optional[float],
        contexto: Optional[Dict]
    ) -> str:
        """Retorna el prompt apropiado segun el tipo de recordatorio"""
        prompts = {
            "consulta": f"""Eres un asistente de nutricion profesional y empatico.

Contexto del paciente:
- Nombre: {paciente.nombre}
- Ultima consulta: hace {dias_sin_consulta or 'muchos'} dias
- Objetivo: {paciente.objetivo or 'mejorar su salud'}
- Progreso de peso: {f'{progreso_peso:+.1f}kg' if progreso_peso else 'no registrado'}
- Meta: {paciente.peso_meta or 'no especificada'}kg

Genera un mensaje de WhatsApp (maximo 160 caracteres) que:
1. Use el nombre del paciente
2. Mencione que es momento de su consulta de seguimiento
3. Lo invite a agendar con tono amigable pero profesional
4. Sea motivador si ha tenido buen progreso
5. Use maximo 1 emoji apropiado

El mensaje debe sentirse personal, no generico o robotico.""",

            "checkin": f"""Genera un mensaje de check-in semanal para {paciente.nombre}.

Contexto:
- Objetivo: {paciente.objetivo or 'mejorar alimentacion'}
- Progreso: {f'{progreso_peso:+.1f}kg' if progreso_peso else 'en proceso'}

Mensaje (maximo 150 caracteres):
- Pregunta como fue la semana
- Interes genuino por su progreso
- Tono amigable y motivador
- Maximo 1 emoji""",

            "motivacional": f"""Genera un mensaje motivacional para {paciente.nombre}.

Contexto:
- Ha perdido: {abs(progreso_peso) if progreso_peso and progreso_peso > 0 else 0}kg
- Objetivo: {paciente.objetivo}
- Dias en tratamiento: {dias_sin_consulta or 0}

Mensaje (maximo 150 caracteres):
- Reconoce su logro especifico
- Motiva a continuar
- Genuino y personal
- 1 emoji de celebracion""",

            "cita_24h": f"""Genera un recordatorio de cita para manana.

Paciente: {paciente.nombre}
Hora de la cita: {contexto.get('hora_cita') if contexto else 'manana'}

Mensaje (maximo 120 caracteres):
- Recordatorio amigable
- Confirma hora
- Pide confirmacion""",
        }
        return prompts.get(tipo, prompts["consulta"])

    def _get_mensaje_fallback(self, tipo: str, paciente: Paciente) -> str:
        """Retorna mensaje generico de fallback si falla la IA"""
        mensajes = {
            "consulta": f"Hola {paciente.nombre}! Es momento de tu consulta de seguimiento. Agendamos una cita esta semana?",
            "checkin": f"Hola {paciente.nombre}! Como va tu semana con el plan alimenticio? Cuentame como te sientes.",
            "motivacional": f"Hola {paciente.nombre}! Vas muy bien, sigue asi. Tu esfuerzo vale la pena!",
            "cita_24h": f"Hola {paciente.nombre}! Recuerda tu cita de manana. Confirmas tu asistencia?",
        }
        return mensajes.get(tipo, f"Hola {paciente.nombre}, te escribo del consultorio de nutricion.")
