import { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import api from '../api/axios';
import { Paciente, Consulta, Progreso } from '../types';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import './Consultas.css';

function Consultas() {
  const [searchParams] = useSearchParams();
  const pacienteIdParam = searchParams.get('paciente_id');

  const [pacientes, setPacientes] = useState<Paciente[]>([]);
  const [pacienteSeleccionado, setPacienteSeleccionado] = useState<string>(pacienteIdParam || '');
  const [consultas, setConsultas] = useState<Consulta[]>([]);
  const [progreso, setProgreso] = useState<Progreso | null>(null);
  const [loading, setLoading] = useState(true);
  const [mostrarFormulario, setMostrarFormulario] = useState(false);
  const [vistaActual, setVistaActual] = useState<'historial' | 'progreso'>('progreso');

  // Formulario de nueva consulta
  const [formData, setFormData] = useState({
    peso: '',
    grasa_corporal: '',
    masa_muscular: '',
    cintura: '',
    cadera: '',
    brazo_derecho: '',
    brazo_izquierdo: '',
    pierna_derecha: '',
    pierna_izquierda: '',
    pecho: '',
    notas_nutriologo: '',
    ajustes_plan: '',
    adherencia_plan: '',
    dificultades_reportadas: '',
    proxima_cita_sugerida: ''
  });

  useEffect(() => {
    cargarPacientes();
  }, []);

  useEffect(() => {
    if (pacienteSeleccionado) {
      cargarConsultas(pacienteSeleccionado);
      cargarProgreso(pacienteSeleccionado);
    }
  }, [pacienteSeleccionado]);

  const cargarPacientes = async () => {
    try {
      setLoading(true);
      const response = await api.get('/pacientes');
      setPacientes(response.data);

      if (response.data.length > 0 && !pacienteSeleccionado) {
        setPacienteSeleccionado(response.data[0].id);
      }
    } catch (error) {
      console.error('Error al cargar pacientes:', error);
      alert('Error al cargar pacientes');
    } finally {
      setLoading(false);
    }
  };

  const cargarConsultas = async (pacienteId: string) => {
    try {
      const response = await api.get(`/consultas/paciente/${pacienteId}`);
      setConsultas(response.data);
    } catch (error) {
      console.error('Error al cargar consultas:', error);
      setConsultas([]);
    }
  };

  const cargarProgreso = async (pacienteId: string) => {
    try {
      const response = await api.get(`/consultas/paciente/${pacienteId}/progreso`);
      setProgreso(response.data);
    } catch (error) {
      console.error('Error al cargar progreso:', error);
      setProgreso(null);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!pacienteSeleccionado) {
      alert('Selecciona un paciente');
      return;
    }

    if (!formData.peso) {
      alert('El peso es obligatorio');
      return;
    }

    try {
      const medidas: any = {};
      if (formData.cintura) medidas.cintura = parseFloat(formData.cintura);
      if (formData.cadera) medidas.cadera = parseFloat(formData.cadera);
      if (formData.brazo_derecho) medidas.brazo_derecho = parseFloat(formData.brazo_derecho);
      if (formData.brazo_izquierdo) medidas.brazo_izquierdo = parseFloat(formData.brazo_izquierdo);
      if (formData.pierna_derecha) medidas.pierna_derecha = parseFloat(formData.pierna_derecha);
      if (formData.pierna_izquierda) medidas.pierna_izquierda = parseFloat(formData.pierna_izquierda);
      if (formData.pecho) medidas.pecho = parseFloat(formData.pecho);

      const consultaData = {
        paciente_id: pacienteSeleccionado,
        peso: parseFloat(formData.peso),
        grasa_corporal: formData.grasa_corporal ? parseFloat(formData.grasa_corporal) : undefined,
        masa_muscular: formData.masa_muscular ? parseFloat(formData.masa_muscular) : undefined,
        medidas: Object.keys(medidas).length > 0 ? medidas : undefined,
        notas_nutriologo: formData.notas_nutriologo || undefined,
        ajustes_plan: formData.ajustes_plan || undefined,
        adherencia_plan: formData.adherencia_plan ? parseInt(formData.adherencia_plan) : undefined,
        dificultades_reportadas: formData.dificultades_reportadas || undefined,
        proxima_cita_sugerida: formData.proxima_cita_sugerida || undefined
      };

      await api.post('/consultas', consultaData);
      alert('Consulta registrada exitosamente');

      // Limpiar formulario
      setFormData({
        peso: '',
        grasa_corporal: '',
        masa_muscular: '',
        cintura: '',
        cadera: '',
        brazo_derecho: '',
        brazo_izquierdo: '',
        pierna_derecha: '',
        pierna_izquierda: '',
        pecho: '',
        notas_nutriologo: '',
        ajustes_plan: '',
        adherencia_plan: '',
        dificultades_reportadas: '',
        proxima_cita_sugerida: ''
      });

      setMostrarFormulario(false);
      cargarConsultas(pacienteSeleccionado);
      cargarProgreso(pacienteSeleccionado);
    } catch (error: any) {
      console.error('Error al crear consulta:', error);
      alert(error.response?.data?.detail || 'Error al crear consulta');
    }
  };

  const getPacienteNombre = () => {
    const paciente = pacientes.find(p => p.id === pacienteSeleccionado);
    return paciente?.nombre || 'Paciente desconocido';
  };

  const formatFecha = (fechaStr: string) => {
    const fecha = new Date(fechaStr);
    return fecha.toLocaleDateString('es-MX', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  const formatFechaCorta = (fechaStr: string) => {
    const fecha = new Date(fechaStr);
    return fecha.toLocaleDateString('es-MX', {
      month: 'short',
      day: 'numeric'
    });
  };

  if (loading) {
    return <div className="loading">Cargando consultas...</div>;
  }

  if (pacientes.length === 0) {
    return (
      <div className="empty-state">
        <p>No hay pacientes registrados</p>
        <p className="text-muted">Primero debes agregar pacientes</p>
      </div>
    );
  }

  return (
    <div className="consultas-container">
      <div className="consultas-header">
        <h1>Consultas Médicas</h1>
        <button className="btn btn-primary" onClick={() => setMostrarFormulario(!mostrarFormulario)}>
          {mostrarFormulario ? 'Cancelar' : '+ Nueva Consulta'}
        </button>
      </div>

      {/* Selector de paciente */}
      <div className="paciente-selector">
        <label>Paciente:</label>
        <select
          value={pacienteSeleccionado}
          onChange={(e) => setPacienteSeleccionado(e.target.value)}
          className="form-select"
        >
          {pacientes.map(paciente => (
            <option key={paciente.id} value={paciente.id}>
              {paciente.nombre}
            </option>
          ))}
        </select>
      </div>

      {/* Formulario de nueva consulta */}
      {mostrarFormulario && (
        <div className="form-card">
          <h2>Nueva Consulta - {getPacienteNombre()}</h2>
          <form onSubmit={handleSubmit}>
            <div className="form-sections">
              {/* Sección: Mediciones Básicas */}
              <div className="form-section">
                <h3>Mediciones Básicas</h3>
                <div className="form-grid">
                  <div className="form-group">
                    <label>Peso (kg) *</label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.peso}
                      onChange={(e) => setFormData({ ...formData, peso: e.target.value })}
                      required
                    />
                  </div>

                  <div className="form-group">
                    <label>Grasa Corporal (%)</label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.grasa_corporal}
                      onChange={(e) => setFormData({ ...formData, grasa_corporal: e.target.value })}
                    />
                  </div>

                  <div className="form-group">
                    <label>Masa Muscular (%)</label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.masa_muscular}
                      onChange={(e) => setFormData({ ...formData, masa_muscular: e.target.value })}
                    />
                  </div>
                </div>
              </div>

              {/* Sección: Medidas Corporales */}
              <div className="form-section">
                <h3>Medidas Corporales (cm)</h3>
                <div className="form-grid">
                  <div className="form-group">
                    <label>Cintura</label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.cintura}
                      onChange={(e) => setFormData({ ...formData, cintura: e.target.value })}
                    />
                  </div>

                  <div className="form-group">
                    <label>Cadera</label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.cadera}
                      onChange={(e) => setFormData({ ...formData, cadera: e.target.value })}
                    />
                  </div>

                  <div className="form-group">
                    <label>Pecho</label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.pecho}
                      onChange={(e) => setFormData({ ...formData, pecho: e.target.value })}
                    />
                  </div>

                  <div className="form-group">
                    <label>Brazo Derecho</label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.brazo_derecho}
                      onChange={(e) => setFormData({ ...formData, brazo_derecho: e.target.value })}
                    />
                  </div>

                  <div className="form-group">
                    <label>Brazo Izquierdo</label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.brazo_izquierdo}
                      onChange={(e) => setFormData({ ...formData, brazo_izquierdo: e.target.value })}
                    />
                  </div>

                  <div className="form-group">
                    <label>Pierna Derecha</label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.pierna_derecha}
                      onChange={(e) => setFormData({ ...formData, pierna_derecha: e.target.value })}
                    />
                  </div>

                  <div className="form-group">
                    <label>Pierna Izquierda</label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.pierna_izquierda}
                      onChange={(e) => setFormData({ ...formData, pierna_izquierda: e.target.value })}
                    />
                  </div>
                </div>
              </div>

              {/* Sección: Notas y Seguimiento */}
              <div className="form-section">
                <h3>Notas y Seguimiento</h3>

                <div className="form-group">
                  <label>Notas de Consulta</label>
                  <textarea
                    rows={4}
                    value={formData.notas_nutriologo}
                    onChange={(e) => setFormData({ ...formData, notas_nutriologo: e.target.value })}
                    placeholder="Observaciones generales de la consulta..."
                  />
                </div>

                <div className="form-group">
                  <label>Ajustes al Plan Nutricional</label>
                  <textarea
                    rows={3}
                    value={formData.ajustes_plan}
                    onChange={(e) => setFormData({ ...formData, ajustes_plan: e.target.value })}
                    placeholder="Cambios realizados al plan..."
                  />
                </div>

                <div className="form-grid">
                  <div className="form-group">
                    <label>Adherencia al Plan (1-10)</label>
                    <input
                      type="number"
                      min="1"
                      max="10"
                      value={formData.adherencia_plan}
                      onChange={(e) => setFormData({ ...formData, adherencia_plan: e.target.value })}
                    />
                  </div>

                  <div className="form-group">
                    <label>Próxima Cita Sugerida</label>
                    <input
                      type="date"
                      value={formData.proxima_cita_sugerida}
                      onChange={(e) => setFormData({ ...formData, proxima_cita_sugerida: e.target.value })}
                    />
                  </div>
                </div>

                <div className="form-group">
                  <label>Dificultades Reportadas</label>
                  <textarea
                    rows={2}
                    value={formData.dificultades_reportadas}
                    onChange={(e) => setFormData({ ...formData, dificultades_reportadas: e.target.value })}
                    placeholder="Dificultades mencionadas por el paciente..."
                  />
                </div>
              </div>
            </div>

            <div className="form-actions">
              <button type="button" className="btn btn-secondary" onClick={() => setMostrarFormulario(false)}>
                Cancelar
              </button>
              <button type="submit" className="btn btn-primary">
                Guardar Consulta
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Tabs de vista */}
      <div className="tabs">
        <button
          className={`tab ${vistaActual === 'progreso' ? 'active' : ''}`}
          onClick={() => setVistaActual('progreso')}
        >
          Progreso
        </button>
        <button
          className={`tab ${vistaActual === 'historial' ? 'active' : ''}`}
          onClick={() => setVistaActual('historial')}
        >
          Historial
        </button>
      </div>

      {/* Vista de Progreso */}
      {vistaActual === 'progreso' && progreso && (
        <div className="progreso-section">
          {/* Stats Cards */}
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-label">Total Consultas</div>
              <div className="stat-value">{progreso.total_consultas}</div>
            </div>

            <div className="stat-card">
              <div className="stat-label">Peso Inicial</div>
              <div className="stat-value">{progreso.peso_inicial?.toFixed(1) || '-'} kg</div>
            </div>

            <div className="stat-card">
              <div className="stat-label">Peso Actual</div>
              <div className="stat-value">{progreso.peso_actual?.toFixed(1) || '-'} kg</div>
            </div>

            <div className="stat-card">
              <div className="stat-label">Peso Meta</div>
              <div className="stat-value">{progreso.peso_meta?.toFixed(1) || '-'} kg</div>
            </div>

            <div className="stat-card success">
              <div className="stat-label">Peso Perdido</div>
              <div className="stat-value">
                {progreso.peso_perdido ? `${progreso.peso_perdido.toFixed(1)} kg` : '-'}
              </div>
            </div>

            <div className="stat-card primary">
              <div className="stat-label">Progreso</div>
              <div className="stat-value">
                {progreso.porcentaje_progreso !== null && progreso.porcentaje_progreso !== undefined
                  ? `${progreso.porcentaje_progreso.toFixed(0)}%`
                  : '-'}
              </div>
            </div>

            <div className="stat-card">
              <div className="stat-label">IMC Inicial</div>
              <div className="stat-value">{progreso.imc_inicial?.toFixed(1) || '-'}</div>
            </div>

            <div className="stat-card">
              <div className="stat-label">IMC Actual</div>
              <div className="stat-value">{progreso.imc_actual?.toFixed(1) || '-'}</div>
            </div>

            <div className="stat-card">
              <div className="stat-label">Adherencia Promedio</div>
              <div className="stat-value">
                {progreso.adherencia_promedio ? `${progreso.adherencia_promedio.toFixed(1)}/10` : '-'}
              </div>
            </div>
          </div>

          {/* Gráfica de Peso */}
          {progreso.historial_peso.length > 0 && (
            <div className="chart-card">
              <h3>Evolución del Peso</h3>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={progreso.historial_peso}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis
                    dataKey="fecha"
                    tickFormatter={formatFechaCorta}
                  />
                  <YAxis
                    domain={['dataMin - 2', 'dataMax + 2']}
                    label={{ value: 'Peso (kg)', angle: -90, position: 'insideLeft' }}
                  />
                  <Tooltip
                    labelFormatter={(label) => formatFecha(label)}
                    formatter={(value: any) => [`${value.toFixed(1)} kg`, 'Peso']}
                  />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="peso"
                    stroke="#8884d8"
                    strokeWidth={2}
                    name="Peso"
                    dot={{ r: 4 }}
                    activeDot={{ r: 6 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      )}

      {/* Vista de Historial */}
      {vistaActual === 'historial' && (
        <div className="historial-section">
          {consultas.length === 0 ? (
            <div className="empty-message">
              <p>No hay consultas registradas para este paciente</p>
              <button className="btn btn-primary" onClick={() => setMostrarFormulario(true)}>
                Registrar Primera Consulta
              </button>
            </div>
          ) : (
            <div className="consultas-list">
              {consultas.map(consulta => (
                <div key={consulta.id} className="consulta-card">
                  <div className="consulta-header">
                    <h3>{formatFecha(consulta.fecha)}</h3>
                    <div className="consulta-badges">
                      {consulta.peso && <span className="badge">Peso: {consulta.peso}kg</span>}
                      {consulta.imc && <span className="badge">IMC: {consulta.imc}</span>}
                      {consulta.adherencia_plan && (
                        <span className="badge success">Adherencia: {consulta.adherencia_plan}/10</span>
                      )}
                    </div>
                  </div>

                  <div className="consulta-body">
                    {consulta.notas_nutriologo && (
                      <div className="consulta-section">
                        <h4>Notas:</h4>
                        <p>{consulta.notas_nutriologo}</p>
                      </div>
                    )}

                    {consulta.ajustes_plan && (
                      <div className="consulta-section">
                        <h4>Ajustes al Plan:</h4>
                        <p>{consulta.ajustes_plan}</p>
                      </div>
                    )}

                    {consulta.dificultades_reportadas && (
                      <div className="consulta-section">
                        <h4>Dificultades:</h4>
                        <p>{consulta.dificultades_reportadas}</p>
                      </div>
                    )}

                    {consulta.medidas && Object.keys(consulta.medidas).length > 0 && (
                      <div className="consulta-section">
                        <h4>Medidas:</h4>
                        <div className="medidas-grid">
                          {consulta.medidas.cintura && <span>Cintura: {consulta.medidas.cintura}cm</span>}
                          {consulta.medidas.cadera && <span>Cadera: {consulta.medidas.cadera}cm</span>}
                          {consulta.medidas.pecho && <span>Pecho: {consulta.medidas.pecho}cm</span>}
                          {consulta.medidas.brazo_derecho && (
                            <span>Brazo D: {consulta.medidas.brazo_derecho}cm</span>
                          )}
                          {consulta.medidas.brazo_izquierdo && (
                            <span>Brazo I: {consulta.medidas.brazo_izquierdo}cm</span>
                          )}
                          {consulta.medidas.pierna_derecha && (
                            <span>Pierna D: {consulta.medidas.pierna_derecha}cm</span>
                          )}
                          {consulta.medidas.pierna_izquierda && (
                            <span>Pierna I: {consulta.medidas.pierna_izquierda}cm</span>
                          )}
                        </div>
                      </div>
                    )}

                    {consulta.proxima_cita_sugerida && (
                      <div className="consulta-section">
                        <h4>Próxima Cita Sugerida:</h4>
                        <p>{formatFecha(consulta.proxima_cita_sugerida)}</p>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default Consultas;
