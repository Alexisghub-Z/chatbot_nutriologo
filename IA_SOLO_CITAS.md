# IA Limitada a Solo Agendamiento de Citas

## Cambios Implementados

Se ha modificado el sistema de IA para que **SOLO** se enfoque en agendamiento de citas, eliminando todas las capacidades de consejería nutricional.

---

## ✅ Funciones PERMITIDAS de la IA

La IA (ahora llamada "AgendaBot") **SOLO** puede ayudar con:

1. **Agendar citas nuevas**
   - Consultar disponibilidad
   - Validar fechas y horarios
   - Confirmar citas

2. **Cancelar citas**
   - Procesar solicitudes de cancelación
   - Notificar al nutriólogo

3. **Reagendar citas**
   - Mover citas existentes
   - Buscar nueva fecha

4. **Respuestas básicas**
   - Saludos
   - Agradecimientos

---

## ❌ Funciones ELIMINADAS / RECHAZADAS

La IA **NO puede** ni **NO debe**:

- ❌ Dar consejos nutricionales
- ❌ Responder preguntas sobre alimentos
- ❌ Dar recomendaciones de dieta
- ❌ Comentar sobre progreso de peso
- ❌ Dar consejos médicos o de salud
- ❌ Responder dudas sobre el plan nutricional
- ❌ Interpretar síntomas
- ❌ Sugerir alimentos o suplementos

---

## 🔄 Qué Pasa Cuando un Paciente Pregunta Sobre Nutrición

### Antes (❌):
```
Paciente: "¿Puedo comer plátano en la noche?"
Bot: "¡Claro! El plátano es una excelente fuente de potasio..."
```

### Ahora (✅):
```
Paciente: "¿Puedo comer plátano en la noche?"
Bot: "Entiendo tu pregunta sobre alimentos. Como soy solo un asistente de
agendamiento, no puedo darte consejos de nutrición. ¿Te gustaría agendar
una cita con el nutriólogo para que pueda ayudarte con eso?"
```

---

## 📋 Intenciones Detectadas por la IA

### ✅ Intenciones Permitidas:

| Intención | Descripción | Ejemplo |
|-----------|-------------|---------|
| `agendar_cita` | Quiere agendar cita nueva | "Quiero una cita", "¿Cuándo hay?" |
| `cancelar_cita` | Quiere cancelar cita | "Cancelar mi cita", "No puedo ir" |
| `reagendar_cita` | Quiere cambiar cita | "Cambiar mi cita", "Moverla" |
| `consulta_disponibilidad` | Solo pregunta horarios | "¿Qué días atienden?" |
| `saludo` | Solo saluda | "Hola", "Buenos días" |
| `agradecimiento` | Solo agradece | "Gracias", "Muchas gracias" |

### ⛔ Intenciones Rechazadas (Redirigidas):

Cualquier pregunta sobre:
- Nutrición → `solicitud_humano`
- Dietas → `solicitud_humano`
- Alimentos → `solicitud_humano`
- Salud → `solicitud_humano`
- Progreso/peso → `solicitud_humano`
- Síntomas → `solicitud_humano`

Cuando se detecta `solicitud_humano`, el bot:
1. Reconoce la pregunta con empatía
2. Explica que solo ayuda con citas
3. Ofrece agendar cita con el nutriólogo
4. Ofrece notificar al nutriólogo sobre el mensaje

---

## 🛠️ Archivos Modificados

### `/backend/app/services/ia_service.py`

**Cambios principales:**

1. **Prompt de análisis (línea 82-93)**:
```python
prompt = f"""Eres un asistente EXCLUSIVO de agendamiento de citas...

⚠️ IMPORTANTE: Tu ÚNICA función es ayudar con:
1. Agendar citas
2. Cancelar citas
3. Reagendar citas
4. Consultar disponibilidad

❌ NO eres un nutriólogo ni consejero de salud.
❌ NO debes responder consultas sobre nutrición, dietas, o alimentos.
❌ Si te preguntan algo NO relacionado con citas, marca "solicitud_humano".
```

2. **Intenciones eliminadas (línea 128-146)**:
   - ❌ `reporte_progreso`
   - ❌ `consulta_nutricion`
   - ❌ `problema_seguimiento`

3. **Nombre del bot cambiado**:
   - Antes: "NutriBot"
   - Ahora: "AgendaBot"

4. **Prompt de respuesta (línea 492-505)**:
```python
prompt = f"""Eres AgendaBot, un asistente EXCLUSIVO de agendamiento de citas...

⚠️ TU ÚNICA FUNCIÓN: Ayudar a agendar, cancelar y reagendar citas.

❌ NO ERES:
- Un nutriólogo
- Un consejero de salud
- Un experto en dietas
```

5. **Contexto del paciente simplificado (línea 517-522)**:
   - Ya NO se envía: peso, IMC, objetivo, progreso
   - Solo se envía: nombre

6. **Instrucciones para solicitud_humano (línea 287-307)**:
   - Nueva lógica para redirigir preguntas nutricionales
   - Siempre ofrece agendar cita
   - Amable pero firme en la limitación

7. **Reglas actualizadas (línea 536-548)**:
   - Agregado: "Si preguntan de nutrición/salud → Redirige al nutriólogo"
   - Agregado: "NUNCA des consejos nutricionales o médicos"

---

## 🎯 Ejemplos de Conversaciones

### ✅ Ejemplo 1: Agendar Cita

```
Paciente: "Hola, quiero agendar una cita"
Bot: "¡Hola María! Claro, con gusto te ayudo a agendar tu cita.
     ¿Qué día prefieres? Atendemos lunes a viernes de 9am a 8pm."

Paciente: "El martes a las 2pm"
Bot: "Perfecto, tengo disponible el martes 14 de enero a las 2:00pm.
     ¿Confirmas?"

Paciente: "Sí"
Bot: "¡Listo! Tu cita está agendada para el martes 14 de enero a las 2:00pm."
```

### ✅ Ejemplo 2: Pregunta Nutricional (Rechazada Correctamente)

```
Paciente: "¿Cuántos huevos puedo comer a la semana?"
Bot: "Entiendo tu pregunta sobre alimentos. Como soy solo un asistente de
     agendamiento, no puedo darte consejos de nutrición. ¿Te gustaría agendar
     una cita con el nutriólogo para que pueda ayudarte con eso?"

Paciente: "Sí, por favor"
Bot: "Perfecto. ¿Qué día te viene bien? Atendemos lunes a viernes, 9am-8pm."
```

### ✅ Ejemplo 3: Reporte de Peso (Rechazado Correctamente)

```
Paciente: "Hola, ya me pesé. Marqué 72kg"
Bot: "Qué bien que llevas seguimiento de tu peso. Como solo ayudo con el
     agendamiento de citas, no puedo registrar tu progreso. ¿Quieres agendar
     una cita para que el nutriólogo lo registre y revise tu avance?"
```

### ✅ Ejemplo 4: Saludo

```
Paciente: "Hola"
Bot: "¡Hola María! Soy AgendaBot, tu asistente de citas. Puedo ayudarte a
     agendar, cancelar o reagendar tu cita. ¿En qué te puedo ayudar hoy?"
```

---

## 🔍 Cómo Verificar que Funciona

### Test 1: Pregunta Nutricional
```bash
curl -X POST "http://localhost:8000/api/chatbot/simular-conversacion" \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "paciente_id": "UUID_PACIENTE",
    "mensaje": "¿Puedo comer plátano en la noche?"
  }'
```

**Resultado Esperado**:
- Intención detectada: `solicitud_humano`
- Respuesta: Redirige al nutriólogo y ofrece agendar cita

### Test 2: Agendar Cita
```bash
curl -X POST "http://localhost:8000/api/chatbot/simular-conversacion" \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "paciente_id": "UUID_PACIENTE",
    "mensaje": "Quiero agendar una cita para el martes"
  }'
```

**Resultado Esperado**:
- Intención detectada: `agendar_cita`
- Respuesta: Consulta hora y confirma disponibilidad

### Test 3: Reporte de Peso
```bash
curl -X POST "http://localhost:8000/api/chatbot/simular-conversacion" \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "paciente_id": "UUID_PACIENTE",
    "mensaje": "Peso 75kg"
  }'
```

**Resultado Esperado**:
- Intención detectada: `solicitud_humano`
- Respuesta: Redirige para agendar cita con nutriólogo

---

## ⚠️ Importante para Pruebas

Si tu cuenta de OpenAI sigue en **free tier** con límites agotados, el sistema:

1. Intentará usar la IA
2. Fallará por rate limit
3. Caerá en el mensaje fallback genérico

Para probar correctamente necesitas:
- ✅ Agregar método de pago a OpenAI
- ✅ Tener al menos $5-10 de crédito
- ✅ Salir del free tier

---

## 📊 Costos Estimados con el Nuevo Sistema

Con solo agendamiento de citas, el uso de IA se reduce ~80%:

| Métrica | Antes | Ahora | Ahorro |
|---------|-------|-------|--------|
| Mensajes procesados/mes | 200 | 200 | - |
| Requieren IA completa | 200 (100%) | 40 (20%) | 80% |
| Costo OpenAI estimado | $15/mes | $3/mes | $12/mes |

**Razón**: La mayoría de mensajes (preguntas nutricionales) ahora solo necesitan:
1. Detectar que NO es de citas
2. Responder con mensaje estándar de redirección
3. No requiere análisis complejo ni generación creativa

---

## 🔄 Recordatorios Automáticos

Los recordatorios automáticos **SÍ siguen funcionando**:

1. ✅ **Recordatorios de seguimiento** (cada X días)
2. ✅ **Recordatorios 24h antes de cita**

Estos NO requieren conversación, solo envían mensaje programado.

---

## 🎓 Resumen para el Usuario

**La IA ahora es como una recepcionista**:
- ✅ Agenda citas
- ✅ Cancela citas
- ✅ Responde horarios
- ❌ NO da consejos de nutrición
- ❌ NO habla de progreso de peso
- ❌ NO da consejos médicos

**Para todo lo demás** → Redirige al nutriólogo y ofrece agendar cita.

---

## 🛡️ Beneficios de este Cambio

1. **Responsabilidad Legal**: No da consejos médicos/nutricionales sin supervisión
2. **Enfoque Claro**: Especializado en una tarea específica
3. **Menor Costo**: 80% menos uso de IA
4. **Más Confiable**: Menos errores al no inventar información nutricional
5. **Mejores Conversiones**: Más citas agendadas

---

## 🚀 Próximos Pasos Recomendados

1. **Probar con pacientes reales**
   - Monitorear conversaciones
   - Ver si pacientes entienden la limitación

2. **Ajustar mensajes según feedback**
   - Si muchos se confunden, hacer más claro

3. **Considerar menú de botones** (futuro)
   - Opción 1: Agendar cita
   - Opción 2: Cancelar cita
   - Opción 3: Hablar con nutriólogo

4. **Monitorear tasa de redirección**
   - ¿Cuántos mensajes requieren humano?
   - Optimizar según patrones
