# 📊 Sistema de Tracking de Costos WhatsApp

Sistema completo para monitorear y optimizar los costos de mensajes de WhatsApp con Twilio.

## 🎯 Características

✅ **Tracking Automático**: Cada mensaje enviado registra su costo automáticamente
✅ **Dashboard Visual**: Visualiza costos en tiempo real con gráficas y métricas
✅ **Desglose Detallado**: Por tipo de mensaje, por paciente, por período
✅ **Proyecciones**: Estimaciones de costos mensuales basadas en uso actual
✅ **Optimización**: Identifica oportunidades para reducir costos
✅ **Histórico**: Análisis de tendencias por mes

---

## 🚀 Instalación

### 1. Ejecutar Migración de Base de Datos

```bash
# Conectar a PostgreSQL
sudo docker exec -it chatbot_nutriologo-db-1 psql -U postgres -d nutriciondb

# Ejecutar migración
\i /docker-entrypoint-initdb.d/migrations/add_costos_fields.sql

# O desde fuera del container
sudo docker exec -i chatbot_nutriologo-db-1 psql -U postgres -d nutriciondb < backend/migrations/add_costos_fields.sql
```

### 2. Reiniciar Backend

```bash
sudo docker compose restart backend
```

### 3. Acceder al Dashboard

Navega a: `http://localhost:5173/estadisticas`

---

## 💰 Estructura de Costos

### Tarifas de Twilio (Fijas)
- **Todos los mensajes**: $0.005 USD

### Tarifas de Meta WhatsApp (México)

| Tipo de Mensaje | Fuera de Ventana | Dentro de Ventana (24h) |
|-----------------|------------------|-------------------------|
| Plantilla de Servicio | $0.0085 | $0.00 (gratis) |
| Formato Libre | No permitido | $0.00 (gratis) |
| Plantilla Marketing | $0.0305 | $0.0305 |
| Plantilla Autenticación | $0.0305 | $0.0305 |

### Costo Total por Tipo

| Tipo de Mensaje | Costo Fuera | Costo Dentro | Ahorro |
|-----------------|-------------|--------------|--------|
| Recordatorio de Seguimiento | $0.0135 | $0.005 | 63% |
| Recordatorio de Cita | $0.0135 | $0.005 | 63% |
| Check-in Semanal | $0.0135 | $0.005 | 63% |
| Mensaje de Conversación | $0.0135 | $0.005 | 63% |

---

## 📡 Endpoints API

### 1. Resumen de Costos
```bash
GET /api/estadisticas/costos/resumen?dias=30
```

**Respuesta**:
```json
{
  "periodo": {
    "dias": 30,
    "fecha_inicio": "2025-12-11T00:00:00",
    "fecha_fin": "2026-01-10T00:00:00"
  },
  "totales": {
    "mensajes_enviados": 450,
    "costo_total": 5.85,
    "costo_twilio": 2.25,
    "costo_meta": 3.60,
    "costo_promedio_mensaje": 0.013
  },
  "desglose_por_tipo": {
    "seguimiento": {
      "cantidad": 150,
      "costo": 2.03,
      "costo_promedio": 0.0135
    },
    "cita_24h": {
      "cantidad": 100,
      "costo": 1.35,
      "costo_promedio": 0.0135
    }
  },
  "optimizacion": {
    "mensajes_en_ventana_servicio": 120,
    "porcentaje_ventana": 26.7,
    "ahorro_estimado": 1.02
  },
  "proyeccion_mensual": {
    "mensajes_estimados": 450,
    "costo_estimado": 5.85
  }
}
```

### 2. Histórico de Costos
```bash
GET /api/estadisticas/costos/historico?meses=6
```

### 3. Estimación de Costos
```bash
GET /api/estadisticas/costos/estimacion?num_pacientes=50&frecuencia_seguimiento=7
```

### 4. Costos por Paciente
```bash
GET /api/estadisticas/costos/por-paciente?dias=30&limite=10
```

---

## 💡 Cómo Optimizar Costos

### 1. **Aprovechar la Ventana de Servicio (24 horas)**

**¿Qué es?**
Después de que un paciente te envía un mensaje, tienes 24 horas para enviarle mensajes **GRATIS** (solo pagas $0.005 de Twilio).

**Cómo aprovecharlo:**
- ✅ Responde rápidamente a mensajes de pacientes
- ✅ Envía información adicional durante esas 24 horas
- ✅ Agrupa mensajes relacionados en la misma ventana

**Ahorro potencial**: Hasta 63% por mensaje ($0.0085 de ahorro)

---

### 2. **Ajustar Frecuencia de Recordatorios**

**Recomendaciones por tipo de paciente:**

- **Paciente Nuevo** (0-2 meses): 3-7 días
  - Necesita más seguimiento
  - Costo: ~$0.25/mes por paciente

- **Paciente Regular** (3-6 meses): 7-14 días
  - Balance entre engagement y costo
  - Costo: ~$0.15/mes por paciente

- **Paciente en Mantenimiento** (+6 meses): 30 días
  - Autonomía establecida
  - Costo: ~$0.08/mes por paciente

**Ahorro potencial**: 20-40% optimizando frecuencias

---

### 3. **Desactivar Notificaciones para Pacientes Inactivos**

Usa el botón "🔕 Desactivar" en la tarjeta de cada paciente para pausar recordatorios automáticos.

**Cuándo desactivar:**
- Paciente no responde hace más de 1 mes
- Paciente pausó tratamiento temporalmente
- Paciente está de viaje/vacaciones

**Ahorro potencial**: Variable, pero evita gastos innecesarios

---

### 4. **Monitorear Pacientes con Alto Costo**

El dashboard muestra el ranking de pacientes por costo. Identifica:
- Pacientes que requieren demasiados recordatorios
- Oportunidades para mejorar engagement
- Casos donde notificaciones no están siendo efectivas

---

## 📈 Ejemplos de Costo Real

### Ejemplo 1: Consultorio Pequeño (10 pacientes)
```
- Recordatorios seguimiento (cada 7 días): 40 mensajes/mes
- Recordatorios de cita: 20 mensajes/mes
- Check-ins semanales: 40 mensajes/mes
- Conversaciones: 60 mensajes/mes

Total mensajes: 160/mes
Costo estimado: $1.65 USD/mes
Costo por paciente: $0.165/mes
```

### Ejemplo 2: Consultorio Mediano (50 pacientes)
```
- Recordatorios seguimiento (cada 7 días): 200 mensajes/mes
- Recordatorios de cita: 100 mensajes/mes
- Check-ins semanales: 200 mensajes/mes
- Conversaciones: 300 mensajes/mes

Total mensajes: 800/mes
Costo estimado: $8.25 USD/mes
Costo por paciente: $0.165/mes
```

### Ejemplo 3: Consultorio Grande (200 pacientes)
```
- Recordatorios seguimiento (cada 7 días): 800 mensajes/mes
- Recordatorios de cita: 400 mensajes/mes
- Check-ins semanales: 800 mensajes/mes
- Conversaciones: 1,200 mensajes/mes

Total mensajes: 3,200/mes
Costo estimado: $33 USD/mes
Costo por paciente: $0.165/mes
```

---

## 🔧 Archivos Modificados/Creados

### Backend
- ✅ `/backend/app/models/recordatorio.py` - Campos de costo agregados
- ✅ `/backend/app/utils/costos.py` - Calculadora de costos
- ✅ `/backend/app/api/estadisticas.py` - Endpoints de estadísticas
- ✅ `/backend/app/scheduler/tasks.py` - Cálculo automático de costos
- ✅ `/backend/migrations/add_costos_fields.sql` - Migración de BD

### Frontend
- ✅ `/frontend/src/pages/Estadisticas.tsx` - Dashboard de costos
- ✅ `/frontend/src/pages/Estadisticas.css` - Estilos
- ✅ `/frontend/src/App.tsx` - Ruta agregada
- ✅ `/frontend/src/components/Layout.tsx` - Link en menú

---

## 🐛 Troubleshooting

### Error: "Column costo_total does not exist"
**Solución**: Ejecuta la migración SQL
```bash
sudo docker exec -i chatbot_nutriologo-db-1 psql -U postgres -d nutriciondb < backend/migrations/add_costos_fields.sql
```

### El dashboard muestra $0.00 en todos los costos
**Causa**: No hay mensajes enviados aún, o la migración no se ejecutó.
**Solución**:
1. Verifica que la migración se haya ejecutado
2. Envía algunos mensajes de prueba
3. Espera que el scheduler ejecute recordatorios automáticos

### Los costos parecen incorrectos
**Verificación**: Ejecuta en PostgreSQL:
```sql
SELECT tipo, COUNT(*), AVG(costo_total), SUM(costo_total)
FROM recordatorios
WHERE estado = 'enviado'
GROUP BY tipo;
```

---

## 📊 Métricas del Dashboard

### Tarjetas de Resumen
1. **Costo Total**: Gasto total en el período seleccionado
2. **Mensajes Enviados**: Cantidad de mensajes enviados
3. **Costo Promedio**: Costo promedio por mensaje
4. **Proyección Mensual**: Estimación de costo mensual

### Desglose por Tipo
- Muestra cantidad, costo total y costo promedio por cada tipo de mensaje

### Optimización
- Porcentaje de mensajes en ventana de servicio
- Ahorro actual por usar ventana de servicio
- Tips para reducir costos

### Estimador
- Calcula costos basándose en configuración actual
- Proyecta costos futuros
- Muestra recomendaciones personalizadas

### Tarifas
- Desglose entre Twilio y Meta
- Tabla informativa de tarifas
- Porcentajes de cada componente

---

## 🎓 Preguntas Frecuentes

**P: ¿El cálculo de costos es exacto?**
R: Sí, usamos las tarifas oficiales de Twilio y Meta. Sin embargo, pueden cambiar sin previo aviso.

**P: ¿Se cobran mensajes fallidos?**
R: Twilio cobra $0.001 por mensajes fallidos. Nuestro sistema no los trackea actualmente.

**P: ¿Puedo exportar los datos de costos?**
R: Actualmente no hay exportación automática, pero puedes consultarlos vía API.

**P: ¿Los costos incluyen impuestos?**
R: No, los costos mostrados no incluyen impuestos que Twilio/Meta puedan aplicar.

**P: ¿Cómo se calcula la "ventana de servicio"?**
R: Actualmente los recordatorios automáticos se marcan como fuera de ventana. Los mensajes de conversación (respuestas) se pueden optimizar.

---

## 📞 Soporte

Para dudas sobre:
- **Tarifas de Twilio**: https://www.twilio.com/pricing/whatsapp
- **Tarifas de Meta**: https://business.whatsapp.com/products/business-pricing
- **Sistema de Costos**: Ver código en `/backend/app/utils/costos.py`

---

## 📝 Changelog

### v1.0.0 (2026-01-10)
- ✅ Sistema de tracking de costos implementado
- ✅ Dashboard de estadísticas visuales
- ✅ Cálculo automático en scheduler
- ✅ 4 endpoints de API para consultas
- ✅ Optimizaciones y recomendaciones
- ✅ Migración de base de datos

---

**🎉 ¡Sistema de Costos Implementado Exitosamente!**

Ahora puedes monitorear tus gastos de WhatsApp en tiempo real y optimizar costos inteligentemente.
