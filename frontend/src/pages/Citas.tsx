import { useState, useEffect } from 'react';
import api from '../api/axios';
import { Cita, Paciente } from '../types';
import './Citas.css';

function Citas() {
  const [citas, setCitas] = useState<Cita[]>([]);
  const [pacientes, setPacientes] = useState<Paciente[]>([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [filtroEstado, setFiltroEstado] = useState<string>('todas');
  const [formData, setFormData] = useState({
    paciente_id: '',
    fecha_hora: '',
    duracion_minutos: 60,
    tipo: 'seguimiento',
    notas: '',
    estado: 'programada'
  });

  useEffect(() => {
    cargarDatos();
  }, []);

  const cargarDatos = async () => {
    try {
      setLoading(true);
      const [citasRes, pacientesRes] = await Promise.all([
        api.get('/citas'),
        api.get('/pacientes')
      ]);
      setCitas(citasRes.data);
      setPacientes(pacientesRes.data);
    } catch (error) {
      console.error('Error al cargar datos:', error);
      alert('Error al cargar datos');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (editingId) {
        await api.put(`/citas/${editingId}`, formData);
      } else {
        await api.post('/citas', formData);
      }
      setShowModal(false);
      resetForm();
      cargarDatos();
    } catch (error) {
      console.error('Error al guardar cita:', error);
      alert('Error al guardar cita');
    }
  };

  const handleEdit = (cita: Cita) => {
    setEditingId(cita.id);
    const fechaHora = new Date(cita.fecha_hora);
    const fechaLocal = new Date(fechaHora.getTime() - fechaHora.getTimezoneOffset() * 60000);
    setFormData({
      paciente_id: cita.paciente_id,
      fecha_hora: fechaLocal.toISOString().slice(0, 16),
      duracion_minutos: cita.duracion_minutos,
      tipo: cita.tipo,
      notas: cita.notas || '',
      estado: cita.estado
    });
    setShowModal(true);
  };

  const handleCancelar = async (id: string) => {
    if (!confirm('¿Estás seguro de cancelar esta cita?')) return;
    try {
      await api.delete(`/citas/${id}`);
      cargarDatos();
    } catch (error) {
      console.error('Error al cancelar cita:', error);
      alert('Error al cancelar cita');
    }
  };

  const handleConfirmar = async (id: string) => {
    try {
      await api.post(`/citas/${id}/confirmar`);
      cargarDatos();
    } catch (error) {
      console.error('Error al confirmar cita:', error);
      alert('Error al confirmar cita');
    }
  };

  const handleCompletar = async (id: string) => {
    try {
      await api.post(`/citas/${id}/completar`);
      cargarDatos();
    } catch (error) {
      console.error('Error al completar cita:', error);
      alert('Error al completar cita');
    }
  };

  const resetForm = () => {
    setFormData({
      paciente_id: '',
      fecha_hora: '',
      duracion_minutos: 60,
      tipo: 'seguimiento',
      notas: '',
      estado: 'programada'
    });
    setEditingId(null);
  };

  const handleOpenModal = () => {
    resetForm();
    setShowModal(true);
  };

  const getPacienteNombre = (pacienteId: string) => {
    const paciente = pacientes.find(p => p.id === pacienteId);
    return paciente?.nombre || 'Paciente desconocido';
  };

  const getEstadoColor = (estado: string) => {
    const colores: Record<string, string> = {
      programada: 'var(--secondary)',
      confirmada: 'var(--primary)',
      completada: 'var(--success)',
      cancelada: 'var(--danger)',
      no_asistio: 'var(--warning)'
    };
    return colores[estado] || 'var(--text-light)';
  };

  const getEstadoLabel = (estado: string) => {
    const labels: Record<string, string> = {
      programada: 'Programada',
      confirmada: 'Confirmada',
      completada: 'Completada',
      cancelada: 'Cancelada',
      no_asistio: 'No asistió'
    };
    return labels[estado] || estado;
  };

  const formatFecha = (fechaStr: string) => {
    const fecha = new Date(fechaStr);
    return fecha.toLocaleString('es-MX', {
      weekday: 'short',
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const citasFiltradas = citas.filter(cita => {
    if (filtroEstado === 'todas') return true;
    if (filtroEstado === 'activas') return ['programada', 'confirmada'].includes(cita.estado);
    return cita.estado === filtroEstado;
  });

  const citasOrdenadas = [...citasFiltradas].sort((a, b) =>
    new Date(b.fecha_hora).getTime() - new Date(a.fecha_hora).getTime()
  );

  if (loading) {
    return <div className="loading">Cargando citas...</div>;
  }

  return (
    <div className="citas-container">
      <div className="header-section">
        <h1>Gestión de Citas</h1>
        <button className="btn btn-primary" onClick={handleOpenModal}>
          + Nueva Cita
        </button>
      </div>

      <div className="filtros-section">
        <button
          className={`filtro-btn ${filtroEstado === 'todas' ? 'active' : ''}`}
          onClick={() => setFiltroEstado('todas')}
        >
          Todas ({citas.length})
        </button>
        <button
          className={`filtro-btn ${filtroEstado === 'activas' ? 'active' : ''}`}
          onClick={() => setFiltroEstado('activas')}
        >
          Activas ({citas.filter(c => ['programada', 'confirmada'].includes(c.estado)).length})
        </button>
        <button
          className={`filtro-btn ${filtroEstado === 'programada' ? 'active' : ''}`}
          onClick={() => setFiltroEstado('programada')}
        >
          Programadas
        </button>
        <button
          className={`filtro-btn ${filtroEstado === 'confirmada' ? 'active' : ''}`}
          onClick={() => setFiltroEstado('confirmada')}
        >
          Confirmadas
        </button>
        <button
          className={`filtro-btn ${filtroEstado === 'completada' ? 'active' : ''}`}
          onClick={() => setFiltroEstado('completada')}
        >
          Completadas
        </button>
      </div>

      <div className="citas-list">
        {citasOrdenadas.map(cita => (
          <div key={cita.id} className="cita-card">
            <div className="cita-main">
              <div className="cita-fecha">
                <div className="fecha-icono">📅</div>
                <div className="fecha-info">
                  <div className="fecha-texto">{formatFecha(cita.fecha_hora)}</div>
                  <div className="duracion">{cita.duracion_minutos} minutos</div>
                </div>
              </div>

              <div className="cita-detalles">
                <h3>{getPacienteNombre(cita.paciente_id)}</h3>
                <div className="cita-meta">
                  <span className="tipo-badge">{cita.tipo}</span>
                  <span
                    className="estado-badge"
                    style={{ backgroundColor: getEstadoColor(cita.estado) }}
                  >
                    {getEstadoLabel(cita.estado)}
                  </span>
                </div>
                {cita.notas && <p className="notas">{cita.notas}</p>}
              </div>
            </div>

            <div className="cita-acciones">
              {cita.estado === 'programada' && (
                <>
                  <button
                    className="btn btn-sm btn-success"
                    onClick={() => handleConfirmar(cita.id)}
                  >
                    Confirmar
                  </button>
                  <button
                    className="btn btn-sm btn-secondary"
                    onClick={() => handleEdit(cita)}
                  >
                    Editar
                  </button>
                  <button
                    className="btn btn-sm btn-danger"
                    onClick={() => handleCancelar(cita.id)}
                  >
                    Cancelar
                  </button>
                </>
              )}

              {cita.estado === 'confirmada' && (
                <>
                  <button
                    className="btn btn-sm btn-success"
                    onClick={() => handleCompletar(cita.id)}
                  >
                    Completar
                  </button>
                  <button
                    className="btn btn-sm btn-secondary"
                    onClick={() => handleEdit(cita)}
                  >
                    Editar
                  </button>
                  <button
                    className="btn btn-sm btn-danger"
                    onClick={() => handleCancelar(cita.id)}
                  >
                    Cancelar
                  </button>
                </>
              )}

              {['completada', 'cancelada', 'no_asistio'].includes(cita.estado) && (
                <button
                  className="btn btn-sm btn-secondary"
                  onClick={() => handleEdit(cita)}
                >
                  Ver detalles
                </button>
              )}
            </div>
          </div>
        ))}
      </div>

      {citasOrdenadas.length === 0 && (
        <div className="empty-state">
          <p>No hay citas {filtroEstado !== 'todas' ? `en estado ${filtroEstado}` : 'registradas'}</p>
          {filtroEstado === 'todas' && (
            <button className="btn btn-primary" onClick={handleOpenModal}>
              Agregar primera cita
            </button>
          )}
        </div>
      )}

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>{editingId ? 'Editar Cita' : 'Nueva Cita'}</h2>
              <button className="btn-close" onClick={() => setShowModal(false)}>×</button>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="form-grid">
                <div className="form-group full-width">
                  <label>Paciente *</label>
                  <select
                    required
                    value={formData.paciente_id}
                    onChange={(e) => setFormData({...formData, paciente_id: e.target.value})}
                  >
                    <option value="">Seleccionar paciente</option>
                    {pacientes.map(paciente => (
                      <option key={paciente.id} value={paciente.id}>
                        {paciente.nombre}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="form-group">
                  <label>Fecha y hora *</label>
                  <input
                    type="datetime-local"
                    required
                    value={formData.fecha_hora}
                    onChange={(e) => setFormData({...formData, fecha_hora: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label>Duración (minutos) *</label>
                  <input
                    type="number"
                    required
                    min="15"
                    step="15"
                    value={formData.duracion_minutos}
                    onChange={(e) => setFormData({...formData, duracion_minutos: parseInt(e.target.value)})}
                  />
                </div>

                <div className="form-group">
                  <label>Tipo de cita *</label>
                  <select
                    required
                    value={formData.tipo}
                    onChange={(e) => setFormData({...formData, tipo: e.target.value})}
                  >
                    <option value="primera_consulta">Primera consulta</option>
                    <option value="seguimiento">Seguimiento</option>
                    <option value="revision">Revisión</option>
                    <option value="urgencia">Urgencia</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Estado *</label>
                  <select
                    required
                    value={formData.estado}
                    onChange={(e) => setFormData({...formData, estado: e.target.value})}
                  >
                    <option value="programada">Programada</option>
                    <option value="confirmada">Confirmada</option>
                    <option value="completada">Completada</option>
                    <option value="cancelada">Cancelada</option>
                    <option value="no_asistio">No asistió</option>
                  </select>
                </div>

                <div className="form-group full-width">
                  <label>Notas</label>
                  <textarea
                    rows={3}
                    value={formData.notas}
                    onChange={(e) => setFormData({...formData, notas: e.target.value})}
                    placeholder="Motivo de la consulta, preparación necesaria, etc."
                  />
                </div>
              </div>

              <div className="modal-actions">
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>
                  Cancelar
                </button>
                <button type="submit" className="btn btn-primary">
                  {editingId ? 'Guardar cambios' : 'Crear cita'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Citas;
