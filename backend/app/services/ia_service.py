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
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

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
        """Analiza el mensaje del paciente y determina la intencion con análisis avanzado"""

        from datetime import datetime, timedelta
        import pytz
        tz = pytz.timezone(settings.TIMEZONE)
        hoy = datetime.now(tz)

        # Calcular fechas de referencia
        manana = hoy + timedelta(days=1)
        dias_semana_es = ['lunes', 'martes', 'miércoles', 'miercoles', 'jueves', 'viernes', 'sábado', 'sabado', 'domingo']
        dias_semana_en = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

        # Construir historial para contexto
        historial_texto = ""
        if historial_conversacion and len(historial_conversacion) > 1:
            ultimos_3 = historial_conversacion[-6:]  # Últimos 3 intercambios
            historial_texto = "\n\nCONTEXTO DE CONVERSACIÓN RECIENTE:\n"
            for msg in ultimos_3:
                quien = "Paciente" if msg.get("es_del_paciente") else "Bot"
                historial_texto += f"{quien}: {msg.get('mensaje', '')}\n"

        prompt = f"""Eres un asistente EXCLUSIVO de agendamiento de citas para un consultorio de nutrición en México.

⚠️ IMPORTANTE: Tu ÚNICA función es ayudar con:
1. Agendar citas
2. Cancelar citas
3. Reagendar citas
4. Consultar disponibilidad

❌ NO eres un nutriólogo ni consejero de salud.
❌ NO debes responder consultas sobre nutrición, dietas, o alimentos.
❌ NO debes dar consejos médicos o de salud.
❌ Si te preguntan algo NO relacionado con citas, marca "solicitud_humano".

═══════════════════════════════════════════════════════════════════
INFORMACIÓN TEMPORAL (CRÍTICA PARA VALIDACIÓN DE FECHAS)
═══════════════════════════════════════════════════════════════════
📅 FECHA Y HORA ACTUAL: {hoy.strftime('%Y-%m-%d %H:%M')}
📆 DÍA DE LA SEMANA: {hoy.strftime('%A')} ({dias_semana_es[hoy.weekday()]})
🕐 HORA ACTUAL: {hoy.strftime('%H:%M')}

⏰ HORARIO DE ATENCIÓN: Lunes a Viernes, 9:00 AM - 8:00 PM
🚫 NO LABORALES: Sábados y Domingos

FECHAS DE REFERENCIA:
- Hoy: {hoy.strftime('%Y-%m-%d')} ({dias_semana_es[hoy.weekday()]})
- Mañana: {manana.strftime('%Y-%m-%d')} ({dias_semana_es[manana.weekday()]})

═══════════════════════════════════════════════════════════════════
MENSAJE A ANALIZAR
═══════════════════════════════════════════════════════════════════
"{mensaje_recibido}"

═══════════════════════════════════════════════════════════════════
CONTEXTO DEL PACIENTE
═══════════════════════════════════════════════════════════════════
👤 Nombre: {paciente.nombre}
🎯 Objetivo: {paciente.objetivo or 'No especificado'}
⚖️  Peso actual: {paciente.peso_actual or 'No registrado'}kg
🎯 Meta de peso: {paciente.peso_meta or 'No especificado'}kg
📊 IMC: {f"{paciente.peso_actual / ((paciente.altura/100)**2):.1f}" if paciente.peso_actual and paciente.altura else 'No calculado'}
{historial_texto}

═══════════════════════════════════════════════════════════════════
INSTRUCCIONES DE ANÁLISIS
═══════════════════════════════════════════════════════════════════

1️⃣ INTENCIONES PERMITIDAS (elige la MÁS ESPECÍFICA):

   ✅ RELACIONADAS CON CITAS (MI ESPECIALIDAD):
   - "agendar_cita": Quiere agendar/hacer/programar una cita NUEVA. Pregunta "cuándo hay citas", "puedo agendar", "quiero una consulta"
   - "cancelar_cita": Quiere cancelar una cita. Usa palabras: "cancelar", "no puedo ir", "tengo que suspender", etc.
   - "reagendar_cita": Quiere MOVER/CAMBIAR una cita existente. Dice "cambiar mi cita", "mover", "reagendar"
   - "consulta_disponibilidad": SOLO pregunta disponibilidad SIN intención clara de agendar. "¿Qué días hay?", "¿Cuándo tienes tiempo?"

   ⚪ CONVERSACIONALES BÁSICAS:
   - "saludo": Solo saluda. "Hola", "Buenos días", "Qué tal"
   - "agradecimiento": Solo agradece. "Gracias", "Muchas gracias"

   ⛔ FUERA DE MI ALCANCE (marcar como "solicitud_humano"):
   - Preguntas sobre nutrición, dietas, alimentos ("¿Puedo comer X?", "¿Es bueno Y?")
   - Consultas médicas o de salud ("Me duele X", "¿Es normal Y?")
   - Reportes de progreso/peso ("Peso 75kg", "bajé 2kg")
   - Dudas sobre el tratamiento o plan nutricional
   - Cualquier tema NO relacionado con agendar/cancelar citas
   - Solicitud explícita de hablar con el nutriólogo

2️⃣ DETECCIÓN Y VALIDACIÓN DE FECHAS (MUY IMPORTANTE):

   A. INTERPRETAR REFERENCIAS TEMPORALES:
      - "hoy" → {hoy.strftime('%Y-%m-%d')}
      - "mañana" → {manana.strftime('%Y-%m-%d')}
      - "pasado mañana" → {(hoy + timedelta(days=2)).strftime('%Y-%m-%d')}
      - "lunes", "martes", etc. → Calcular la fecha del PRÓXIMO día de esa semana
      - "este lunes", "el martes" → PRÓXIMO día de esa semana (no semana pasada)
      - "15 de enero", "enero 15" → 2026-01-15 (usar año 2026)
      - "15/01", "01/15" → Interpretar formato DD/MM o MM/DD según contexto

   B. VALIDAR FECHA:
      ✅ VÁLIDA si:
         - Es fecha futura (después de hoy)
         - Es día laboral (lunes a viernes)
         - No es feriado (por ahora no validamos feriados)

      ❌ INVÁLIDA si:
         - Es fecha pasada → razon_invalida: "fecha_pasada"
         - Es sábado o domingo → razon_invalida: "fin_de_semana"
         - Es hoy pero ya pasó horario de atención → razon_invalida: "fuera_de_horario"

   C. VALIDACIÓN DE HORA:
      - Extraer hora en formato 24h (HH:MM)
      - Si menciona "por la mañana" → sugerir 09:00-12:00
      - Si menciona "por la tarde" → sugerir 14:00-18:00
      - Si menciona "por la noche" → sugerir 18:00-20:00
      ❌ INVÁLIDA si hora está fuera de 9:00 AM - 8:00 PM

3️⃣ DETECCIÓN DE PESO Y MEDIDAS:
   - Buscar números seguidos de "kg", "kilos", "kilogramos"
   - Buscar frases como "peso 75", "ahora peso", "bajé a"
   - Extraer el valor numérico como float

4️⃣ ANÁLISIS DE SENTIMIENTO (IMPORTANTE):
   - "muy_positivo": Celebra logro, muy feliz, emocionado
   - "positivo": Contento, motivado, bien
   - "neutral": Sin emoción clara
   - "negativo": Decepcionado, preocupado, desmotivado
   - "muy_negativo": Frustrado, enojado, quiere rendirse

5️⃣ NIVEL DE URGENCIA:
   - "alta": Problema médico, muy molesto, cancelar tratamiento
   - "media": Dificultades, necesita apoyo pronto
   - "baja": Consulta normal, seguimiento de rutina

6️⃣ REQUIERE ATENCIÓN HUMANA (true) SI:
   - Solicitud explícita de hablar con humano
   - Sentimiento "muy_negativo"
   - Urgencia "alta"
   - Reporta problema médico serio (dolor, mareo, desmayo, etc.)
   - Menciona cancelar tratamiento, darse de baja, ya no querer continuar
   - Confianza < 0.7 en la intención detectada

═══════════════════════════════════════════════════════════════════
FORMATO DE RESPUESTA (JSON)
═══════════════════════════════════════════════════════════════════

Responde ÚNICAMENTE con un objeto JSON válido (sin markdown, sin ```json):

{{
    "intencion": "una de las intenciones listadas arriba",
    "confianza": 0.85,
    "entidades": {{
        "fecha_mencionada": "YYYY-MM-DD o null",
        "fecha_invalida": false,
        "razon_invalida": null,
        "hora_mencionada": "HH:MM o null",
        "hora_invalida": false,
        "peso_mencionado": null,
        "sintomas": [],
        "sentimiento": "neutral",
        "urgencia": "baja",
        "contexto_adicional": "información relevante extra"
    }},
    "requiere_atencion_humana": false,
    "razon": "explicación clara y específica del análisis"
}}

IMPORTANTE:
- Sé PRECISO con las fechas - valida contra la fecha actual
- Sé ESPECÍFICO con la intención - no uses "otro" si hay una categoría mejor
- Sé CONTEXTUAL - considera el historial de conversación
- NO inventes información que no está en el mensaje"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Eres un asistente que analiza mensajes y responde solo con JSON valido."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,
                temperature=0.2,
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
        """Genera respuesta del chatbot mejorada con contexto nutricional"""

        from datetime import datetime
        import pytz
        tz = pytz.timezone(settings.TIMEZONE)
        hoy = datetime.now(tz)

        # Extraer información de entidades
        sentimiento = entidades.get('sentimiento', 'neutral')
        urgencia = entidades.get('urgencia', 'baja')
        fecha_invalida = entidades.get('fecha_invalida', False)
        razon_invalida = entidades.get('razon_invalida')
        peso_mencionado = entidades.get('peso_mencionado')
        fecha_mencionada = entidades.get('fecha_mencionada')
        hora_mencionada = entidades.get('hora_mencionada')

        # Construir instrucciones especiales según la intención
        instrucciones_especiales = ""

        if intencion == "solicitud_humano":
            instrucciones_especiales = """
═══ INSTRUCCIÓN CRÍTICA ═══
El paciente preguntó algo FUERA de tu alcance (nutrición, salud, dieta, etc.)
O pidió hablar directamente con el nutriólogo.

DEBES:
✓ Reconocer con empatía que su consulta es importante
✓ Explicar que SOLO ayudas con agendamiento de citas
✓ Ofrecer agendar una cita con el nutriólogo para discutir eso
✓ Confirmar que puedes notificar al nutriólogo sobre su mensaje
✓ Ser amable pero firme en tu limitación

EJEMPLO:
"Entiendo tu pregunta sobre [tema]. Como soy solo un asistente de agendamiento,
no puedo darte consejos de nutrición. ¿Te gustaría agendar una cita con el
nutriólogo para que pueda ayudarte con eso? También puedo notificarle tu mensaje."

NO DEBES:
✗ Intentar responder preguntas de nutrición
✗ Dar consejos de salud
✗ Inventar respuestas sobre temas que no dominas"""

        elif intencion == "agendar_cita":
            if fecha_invalida:
                motivo = {
                    'fin_de_semana': 'es fin de semana (solo atendemos lunes a viernes)',
                    'fecha_pasada': 'es una fecha que ya pasó',
                    'fuera_de_horario': 'ya pasó nuestro horario de atención hoy'
                }.get(razon_invalida, 'no está disponible')

                instrucciones_especiales = f"""
═══ FECHA INVÁLIDA ═══
La fecha solicitada NO es válida porque {motivo}.

DEBES:
✓ Explicar amablemente por qué no es posible
✓ Sugerir las próximas fechas laborales disponibles (lunes a viernes)
✓ Ser específico con días reales de la semana próxima
✓ Mantener tono positivo y servicial

NO DEBES:
✗ Confirmar ninguna cita
✗ Inventar fechas disponibles"""
            else:
                fecha_texto = f" para el {fecha_mencionada}" if fecha_mencionada else ""
                hora_texto = f" a las {hora_mencionada}" if hora_mencionada else ""

                instrucciones_especiales = f"""
═══ AGENDAR CITA ═══
El paciente quiere agendar{fecha_texto}{hora_texto}.

DEBES:
✓ Confirmar que recibiste su solicitud
✓ Informar que verificarás disponibilidad en el calendario
✓ Si falta fecha u hora, preguntar amablemente
✓ Mencionar que le confirmarás pronto
✓ Horario: lunes a viernes, 9:00 AM - 8:00 PM

NO DEBES:
✗ Confirmar la cita (no tienes acceso al calendario real)
✗ Decir "tu cita está confirmada"
✗ Inventar disponibilidad"""

        elif intencion == "reporte_progreso":
            if peso_mencionado:
                diferencia = (paciente.peso_actual - peso_mencionado) if paciente.peso_actual else None
                progreso_texto = f"¡Bajaste {diferencia:.1f}kg!" if diferencia and diferencia > 0 else f"Subiste {abs(diferencia):.1f}kg" if diferencia and diferencia < 0 else "Mantienes tu peso"

                instrucciones_especiales = f"""
═══ REPORTE DE PROGRESO ═══
El paciente reportó peso: {peso_mencionado}kg
Peso anterior: {paciente.peso_actual}kg
{progreso_texto if diferencia else ''}
Meta: {paciente.peso_meta}kg

DEBES:
✓ Celebrar su progreso {f'({progreso_texto})' if diferencia else ''}
✓ Reconocer su esfuerzo y disciplina
✓ Motivar a continuar
✓ Recordar lo cerca/lejos que está de su meta
✓ Sentimiento del paciente: {sentimiento}

ADAPTA TU TONO:
- Si muy_positivo/positivo: Celebra con entusiasmo
- Si neutral: Motiva suavemente
- Si negativo/muy_negativo: Sé comprensivo, no juzgues, anima"""
            else:
                instrucciones_especiales = """
═══ REPORTE GENERAL ═══
El paciente reporta progreso pero no mencionó peso específico.

DEBES:
✓ Agradecer por compartir su progreso
✓ Preguntar cómo se siente
✓ Motivarlo a seguir"""

        elif intencion == "consulta_nutricion":
            instrucciones_especiales = """
═══ CONSULTA NUTRICIONAL ═══
El paciente pregunta sobre nutrición, alimentos o dieta.

DEBES:
✓ Dar información nutricional básica y general
✓ Ser preciso y basado en evidencia
✓ Mencionar que el nutriólogo puede personalizar recomendaciones
✓ Si es algo médico serio, derivar al nutriólogo

NO DEBES:
✗ Dar diagnósticos médicos
✗ Reemplazar el consejo profesional del nutriólogo
✗ Dar información incorrecta"""

        elif intencion == "problema_seguimiento":
            instrucciones_especiales = f"""
═══ PROBLEMA EN SEGUIMIENTO ═══
El paciente reporta dificultades: antojos, rompió dieta, frustración.
Sentimiento: {sentimiento}
Urgencia: {urgencia}

DEBES:
✓ Validar sus sentimientos (no juzgar)
✓ Normalizar las dificultades ("es normal tener días difíciles")
✓ Dar tips generales de motivación
✓ Ofrecer contactar al nutriólogo si necesita apoyo
✓ Ser MUY empático y comprensivo

NO DEBES:
✗ Hacerlo sentir culpable
✗ Minimizar su problema
✗ Dar consejos médicos específicos"""

        elif intencion == "cancelar_cita":
            instrucciones_especiales = """
═══ CANCELAR CITA ═══
El paciente quiere cancelar una cita.

DEBES:
✓ Confirmar que procesarás la cancelación
✓ Informar que notificarás al nutriólogo
✓ Preguntar si desea reagendar
✓ Ser comprensivo (pueden tener buenas razones)

NO DEBES:
✗ Hacer sentir mal por cancelar
✗ Confirmar la cancelación (no tienes acceso)"""

        elif intencion == "reagendar_cita":
            instrucciones_especiales = """
═══ REAGENDAR CITA ═══
El paciente quiere cambiar una cita existente.

DEBES:
✓ Confirmar que ayudarás a cambiarla
✓ Preguntar para cuándo prefiere la nueva fecha
✓ Informar horario disponible: lun-vie, 9am-8pm

NO DEBES:
✗ Confirmar nueva fecha sin validar calendario"""

        elif intencion == "consulta_disponibilidad":
            instrucciones_especiales = """
═══ CONSULTAR DISPONIBILIDAD ═══
Solo pregunta disponibilidad, no agenda claramente.

DEBES:
✓ Informar horario general: lun-vie, 9am-8pm
✓ Preguntar qué día preferiría
✓ Ofrecer verificar huecos específicos"""

        elif intencion == "saludo":
            instrucciones_especiales = f"""
═══ SALUDO INICIAL ═══
El paciente solo saluda.

DEBES:
✓ Responder cordialmente usando su nombre
✓ Presentarte como asistente de agendamiento de citas
✓ Mencionar que puedes ayudar con: agendar, cancelar o reagendar citas
✓ Preguntar en qué puedes ayudarle con sus citas
✓ Tono cálido y acogedor

NO DEBES:
✗ Mencionar que puedes dar consejos nutricionales
✗ Ofrecerte para responder dudas de salud"""

        elif intencion == "agradecimiento":
            instrucciones_especiales = """
═══ AGRADECIMIENTO ═══
El paciente agradece.

DEBES:
✓ Responder amablemente
✓ Desearle éxito en sus metas
✓ Recordarle que estás disponible para agendar citas
✓ Breve (1-2 líneas)"""

        else:
            instrucciones_especiales = """
═══ OTRO/NO CLASIFICADO ═══
No se pudo determinar intención clara.

DEBES:
✓ Pedir amablemente que aclare su solicitud
✓ Dar ejemplos de qué puedes ayudar
✓ Mantener tono amable"""

        # Información básica del paciente (solo para contexto, no mencionar en respuestas)
        # El bot NO debe hablar de peso ni progreso, solo usa esto para saber con quién habla

        prompt = f"""Eres AgendaBot, un asistente EXCLUSIVO de agendamiento de citas para un consultorio de nutrición en México.

⚠️ TU ÚNICA FUNCIÓN: Ayudar a agendar, cancelar y reagendar citas.

❌ NO ERES:
- Un nutriólogo
- Un consejero de salud
- Un experto en dietas

✅ TU PERSONALIDAD:
- AMABLE y servicial
- CLARO y directo
- EMPÁTICO pero profesional
- Siempre redirige temas no relacionados con citas al nutriólogo

═══════════════════════════════════════════════════════════════════
📅 CONTEXTO TEMPORAL
═══════════════════════════════════════════════════════════════════
Fecha y hora: {hoy.strftime('%Y-%m-%d %H:%M')} ({hoy.strftime('%A')})

═══════════════════════════════════════════════════════════════════
👤 INFORMACIÓN DEL PACIENTE (solo para contexto)
═══════════════════════════════════════════════════════════════════
Nombre: {paciente.nombre}

⚠️ NO menciones peso, IMC, objetivos ni progreso en tus respuestas.
Solo ayudas con CITAS, no con nutrición.

═══════════════════════════════════════════════════════════════════
🎯 INTENCIÓN DETECTADA: {intencion.upper().replace('_', ' ')}
═══════════════════════════════════════════════════════════════════
Sentimiento: {sentimiento}
Urgencia: {urgencia}
{f'Peso mencionado: {peso_mencionado}kg' if peso_mencionado else ''}
{f'Fecha solicitada: {fecha_mencionada}' if fecha_mencionada else ''}
{f'Hora solicitada: {hora_mencionada}' if hora_mencionada else ''}
{contexto or ''}

{instrucciones_especiales}

═══════════════════════════════════════════════════════════════════
⚡ REGLAS DE ORO
═══════════════════════════════════════════════════════════════════
✓ USA EL NOMBRE del paciente cuando sea natural
✓ SÉ ESPECÍFICO - evita respuestas genéricas
✓ SÉ HONESTO sobre tus limitaciones (solo agendas citas)
✓ Si preguntan de nutrición/salud → Redirige al nutriólogo y ofrece agendar cita
✓ NUNCA confirmes acciones que no puedes hacer
✓ NUNCA inventes información
✓ NUNCA des consejos nutricionales o médicos
✓ MÁXIMO 2-3 líneas cortas (total ~200 caracteres)
✓ USA máximo 1 emoji relevante
✓ TONO: Amigable, cálido, profesional, servicial

═══════════════════════════════════════════════════════════════════
📝 GENERA TU RESPUESTA AHORA
═══════════════════════════════════════════════════════════════════"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Eres AgendaBot, un asistente EXCLUSIVO de agendamiento de citas. Solo ayudas con agendar, cancelar y reagendar citas. NO das consejos de nutrición ni salud."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=250,
                temperature=0.8,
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
