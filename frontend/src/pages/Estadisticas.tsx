import { useState, useEffect } from 'react';
import api from '../api/axios';
import './Estadisticas.css';

interface ResumenCostos {
  periodo: {
    dias: number;
    fecha_inicio: string;
    fecha_fin: string;
  };
  totales: {
    mensajes_enviados: number;
    costo_total: number;
    costo_twilio: number;
    costo_meta: number;
    costo_promedio_mensaje: number;
  };
  desglose_por_tipo: {
    [key: string]: {
      cantidad: number;
      costo: number;
      costo_promedio: number;
    };
  };
  optimizacion: {
    mensajes_en_ventana_servicio: number;
    porcentaje_ventana: number;
    ahorro_estimado: number;
  };
  promedios_diarios: {
    mensajes: number;
    costo: number;
  };
  proyeccion_mensual: {
    mensajes_estimados: number;
    costo_estimado: number;
  };
}

interface Estimacion {
  parametros: {
    num_pacientes: number;
    frecuencia_seguimiento_dias: number;
    citas_promedio_mes: number;
    mensajes_conversacion_mes: number;
  };
  estimacion: {
    num_pacientes: number;
    desglose: {
      [key: string]: {
        cantidad: number;
        costo: number;
      };
    };
    total_mensajes: number;
    costo_total_mes: number;
    costo_promedio_por_paciente: number;
  };
  recomendaciones: Array<{
    tipo: string;
    descripcion: string;
    ahorro_potencial: string;
  }>;
}

function Estadisticas() {
  const [resumen, setResumen] = useState<ResumenCostos | null>(null);
  const [estimacion, setEstimacion] = useState<Estimacion | null>(null);
  const [loading, setLoading] = useState(true);
  const [periodoSeleccionado, setPeriodoSeleccionado] = useState(30);

  useEffect(() => {
    cargarDatos();
  }, [periodoSeleccionado]);

  const cargarDatos = async () => {
    try {
      setLoading(true);

      // Cargar resumen de costos
      const resumenRes = await api.get(`/estadisticas/costos/resumen?dias=${periodoSeleccionado}`);
      setResumen(resumenRes.data);

      // Cargar estimación
      const estimacionRes = await api.get('/estadisticas/costos/estimacion');
      setEstimacion(estimacionRes.data);

    } catch (error) {
      console.error('Error al cargar datos del dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const getTipoLabel = (tipo: string): string => {
    const labels: { [key: string]: string } = {
      'seguimiento': 'Recordatorios de Seguimiento',
      'cita_24h': 'Recordatorios de Cita (24h)',
      'checkin': 'Check-ins Semanales',
      'consulta': 'Recordatorios de Consulta',
      'conversacion': 'Mensajes de Conversación'
    };
    return labels[tipo] || tipo;
  };

  const getTipoIcon = (tipo: string): string => {
    const icons: { [key: string]: string } = {
      'seguimiento': '📅',
      'cita_24h': '⏰',
      'checkin': '📊',
      'consulta': '🔔',
      'conversacion': '💬'
    };
    return icons[tipo] || '📨';
  };

  if (loading) {
    return <div className="loading">Cargando estadísticas...</div>;
  }

  return (
    <div className="estadisticas-container">
      <div className="header-section">
        <h1>📊 Estadísticas de Costos WhatsApp</h1>
        <div className="periodo-selector">
          <label>Período:</label>
          <select
            value={periodoSeleccionado}
            onChange={(e) => setPeriodoSeleccionado(Number(e.target.value))}
          >
            <option value={7}>Últimos 7 días</option>
            <option value={30}>Últimos 30 días</option>
            <option value={60}>Últimos 60 días</option>
            <option value={90}>Últimos 90 días</option>
          </select>
        </div>
      </div>

      {/* Tarjetas de Resumen */}
      {resumen && (
        <div className="resumen-grid">
          <div className="stat-card costo-total">
            <div className="stat-icon">💰</div>
            <div className="stat-content">
              <h3>Costo Total</h3>
              <p className="stat-value">${resumen.totales.costo_total.toFixed(2)} USD</p>
              <small>{periodoSeleccionado} días</small>
            </div>
          </div>

          <div className="stat-card mensajes">
            <div className="stat-icon">📨</div>
            <div className="stat-content">
              <h3>Mensajes Enviados</h3>
              <p className="stat-value">{resumen.totales.mensajes_enviados.toLocaleString()}</p>
              <small>Promedio: {resumen.promedios_diarios.mensajes}/día</small>
            </div>
          </div>

          <div className="stat-card promedio">
            <div className="stat-icon">📊</div>
            <div className="stat-content">
              <h3>Costo Promedio</h3>
              <p className="stat-value">${resumen.totales.costo_promedio_mensaje.toFixed(5)}</p>
              <small>por mensaje</small>
            </div>
          </div>

          <div className="stat-card proyeccion">
            <div className="stat-icon">📈</div>
            <div className="stat-content">
              <h3>Proyección Mensual</h3>
              <p className="stat-value">${resumen.proyeccion_mensual.costo_estimado.toFixed(2)}</p>
              <small>{resumen.proyeccion_mensual.mensajes_estimados} mensajes/mes</small>
            </div>
          </div>
        </div>
      )}

      {/* Desglose por Tipo */}
      {resumen && Object.keys(resumen.desglose_por_tipo).length > 0 && (
        <div className="section">
          <h2>💬 Desglose por Tipo de Mensaje</h2>
          <div className="desglose-grid">
            {Object.entries(resumen.desglose_por_tipo).map(([tipo, datos]) => (
              <div key={tipo} className="desglose-card">
                <div className="desglose-header">
                  <span className="tipo-icon">{getTipoIcon(tipo)}</span>
                  <h4>{getTipoLabel(tipo)}</h4>
                </div>
                <div className="desglose-stats">
                  <div className="desglose-stat">
                    <span className="label">Cantidad:</span>
                    <span className="value">{datos.cantidad}</span>
                  </div>
                  <div className="desglose-stat">
                    <span className="label">Costo Total:</span>
                    <span className="value">${datos.costo.toFixed(2)}</span>
                  </div>
                  <div className="desglose-stat">
                    <span className="label">Costo Promedio:</span>
                    <span className="value">${datos.costo_promedio.toFixed(5)}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Optimización */}
      {resumen && (
        <div className="section optimizacion-section">
          <h2>⚡ Oportunidades de Optimización</h2>
          <div className="optimizacion-card">
            <div className="optimizacion-stat">
              <div className="opt-icon">🎯</div>
              <div className="opt-content">
                <h4>Ventana de Servicio</h4>
                <p className="opt-value">{resumen.optimizacion.porcentaje_ventana.toFixed(1)}%</p>
                <p className="opt-description">
                  {resumen.optimizacion.mensajes_en_ventana_servicio} mensajes enviados dentro de la ventana de 24h
                </p>
                <p className="opt-ahorro">
                  💚 Ahorro actual: ${resumen.optimizacion.ahorro_estimado.toFixed(2)}
                </p>
              </div>
            </div>
          </div>

          <div className="tips-container">
            <div className="tip">
              <span className="tip-icon">💡</span>
              <p><strong>Tip:</strong> Responde rápidamente a mensajes de pacientes para aprovechar la ventana de servicio de 24h y enviar mensajes gratis.</p>
            </div>
            <div className="tip">
              <span className="tip-icon">💡</span>
              <p><strong>Tip:</strong> Ajusta la frecuencia de recordatorios según el engagement de cada paciente para optimizar costos.</p>
            </div>
          </div>
        </div>
      )}

      {/* Estimador */}
      {estimacion && (
        <div className="section estimacion-section">
          <h2>🧮 Estimador de Costos</h2>
          <div className="estimacion-card">
            <div className="estimacion-header">
              <h3>Configuración Actual</h3>
              <div className="estimacion-params">
                <div className="param">
                  <span className="param-label">Pacientes Activos:</span>
                  <span className="param-value">{estimacion.parametros.num_pacientes}</span>
                </div>
                <div className="param">
                  <span className="param-label">Frecuencia Seguimiento:</span>
                  <span className="param-value">{estimacion.parametros.frecuencia_seguimiento_dias} días</span>
                </div>
                <div className="param">
                  <span className="param-label">Citas/mes:</span>
                  <span className="param-value">{estimacion.parametros.citas_promedio_mes}</span>
                </div>
              </div>
            </div>

            <div className="estimacion-resultado">
              <div className="resultado-principal">
                <h4>Costo Mensual Estimado</h4>
                <p className="costo-estimado">${estimacion.estimacion.costo_total_mes.toFixed(2)}</p>
                <small>{estimacion.estimacion.total_mensajes} mensajes/mes</small>
              </div>
              <div className="resultado-secundario">
                <p>Costo por paciente: <strong>${estimacion.estimacion.costo_promedio_por_paciente.toFixed(4)}/mes</strong></p>
              </div>
            </div>

            {estimacion.recomendaciones && estimacion.recomendaciones.length > 0 && (
              <div className="recomendaciones">
                <h4>📌 Recomendaciones</h4>
                {estimacion.recomendaciones.map((rec, index) => (
                  <div key={index} className="recomendacion">
                    <p className="rec-desc">{rec.descripcion}</p>
                    <p className="rec-ahorro">💰 {rec.ahorro_potencial}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Desglose de Costos Twilio vs Meta */}
      {resumen && (
        <div className="section desglose-costos-section">
          <h2>🔍 Desglose de Tarifas</h2>
          <div className="tarifas-grid">
            <div className="tarifa-card twilio">
              <h4>Twilio (Fijo)</h4>
              <p className="tarifa-valor">${resumen.totales.costo_twilio.toFixed(2)}</p>
              <p className="tarifa-desc">$0.005 por mensaje</p>
              <div className="tarifa-porcentaje">
                {((resumen.totales.costo_twilio / resumen.totales.costo_total) * 100).toFixed(0)}%
              </div>
            </div>

            <div className="tarifa-card meta">
              <h4>Meta WhatsApp</h4>
              <p className="tarifa-valor">${resumen.totales.costo_meta.toFixed(2)}</p>
              <p className="tarifa-desc">Variable según tipo</p>
              <div className="tarifa-porcentaje">
                {((resumen.totales.costo_meta / resumen.totales.costo_total) * 100).toFixed(0)}%
              </div>
            </div>
          </div>

          <div className="info-tarifas">
            <h4>ℹ️ Información de Tarifas</h4>
            <table className="tarifas-table">
              <thead>
                <tr>
                  <th>Tipo de Mensaje</th>
                  <th>Twilio</th>
                  <th>Meta</th>
                  <th>Total</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Plantilla Servicio (fuera ventana)</td>
                  <td>$0.005</td>
                  <td>$0.0085</td>
                  <td>$0.0135</td>
                </tr>
                <tr>
                  <td>Plantilla Servicio (dentro ventana)</td>
                  <td>$0.005</td>
                  <td>$0.00</td>
                  <td>$0.005</td>
                </tr>
                <tr>
                  <td>Mensaje Conversación (dentro ventana)</td>
                  <td>$0.005</td>
                  <td>$0.00</td>
                  <td>$0.005</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

export default Estadisticas;
