import { useState, useEffect } from 'react';
import api from '../api/axios';
import { Paciente } from '../types';
import './Pacientes.css';

function Pacientes() {
  const [pacientes, setPacientes] = useState<Paciente[]>([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [formData, setFormData] = useState<Partial<Paciente>>({
    nombre: '',
    telefono: '',
    email: '',
    peso_actual: undefined,
    peso_meta: undefined,
    altura: undefined,
    fecha_nacimiento: '',
    condiciones_medicas: '',
    alergias: '',
    objetivo_nutricional: '',
    frecuencia_seguimiento: 7
  });

  useEffect(() => {
    cargarPacientes();
  }, []);

  const cargarPacientes = async () => {
    try {
      setLoading(true);
      const response = await api.get('/pacientes');
      setPacientes(response.data);
    } catch (error) {
      console.error('Error al cargar pacientes:', error);
      alert('Error al cargar pacientes');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      // Convertir strings a arrays para campos que lo requieren
      const dataToSend = {
        ...formData,
        alergias: formData.alergias ? formData.alergias.split(',').map(a => a.trim()).filter(Boolean) : [],
        restricciones_alimentarias: [],
        condiciones_medicas: formData.condiciones_medicas ? formData.condiciones_medicas.split(',').map(c => c.trim()).filter(Boolean) : [],
        objetivo: formData.objetivo_nutricional || undefined,
        objetivo_nutricional: undefined // Remover este campo
      };

      if (editingId) {
        await api.put(`/pacientes/${editingId}`, dataToSend);
      } else {
        await api.post('/pacientes', dataToSend);
      }
      setShowModal(false);
      resetForm();
      cargarPacientes();
    } catch (error) {
      console.error('Error al guardar paciente:', error);
      alert('Error al guardar paciente');
    }
  };

  const handleEdit = (paciente: Paciente) => {
    setEditingId(paciente.id);
    setFormData({
      nombre: paciente.nombre,
      telefono: paciente.telefono,
      email: paciente.email || '',
      peso_actual: paciente.peso_actual,
      peso_meta: paciente.peso_meta,
      altura: paciente.altura,
      fecha_nacimiento: paciente.fecha_nacimiento || '',
      condiciones_medicas: Array.isArray(paciente.condiciones_medicas) ? paciente.condiciones_medicas.join(', ') : (paciente.condiciones_medicas || ''),
      alergias: Array.isArray(paciente.alergias) ? paciente.alergias.join(', ') : (paciente.alergias || ''),
      objetivo_nutricional: paciente.objetivo || '',
      frecuencia_seguimiento: paciente.frecuencia_seguimiento || 7
    });
    setShowModal(true);
  };

  const handleDelete = async (id: string) => {
    if (!confirm('¿Estás seguro de eliminar este paciente?')) return;
    try {
      await api.delete(`/pacientes/${id}`);
      cargarPacientes();
    } catch (error) {
      console.error('Error al eliminar paciente:', error);
      alert('Error al eliminar paciente');
    }
  };

  const toggleNotificaciones = async (id: string, nuevoEstado: boolean) => {
    try {
      await api.patch(`/pacientes/${id}`, {
        recordatorios_activos: nuevoEstado
      });

      // Actualizar el estado local
      setPacientes(pacientes.map(p =>
        p.id === id ? { ...p, recordatorios_activos: nuevoEstado } : p
      ));

      alert(nuevoEstado
        ? '✓ Notificaciones activadas. El paciente recibirá recordatorios automáticos.'
        : '✗ Notificaciones desactivadas. El paciente no recibirá recordatorios automáticos.'
      );
    } catch (error) {
      console.error('Error al cambiar estado de notificaciones:', error);
      alert('Error al cambiar el estado de las notificaciones');
    }
  };

  const resetForm = () => {
    setFormData({
      nombre: '',
      telefono: '',
      email: '',
      peso_actual: undefined,
      peso_meta: undefined,
      altura: undefined,
      fecha_nacimiento: '',
      condiciones_medicas: '',
      alergias: '',
      objetivo_nutricional: '',
      frecuencia_seguimiento: 7
    });
    setEditingId(null);
  };

  const handleOpenModal = () => {
    resetForm();
    setShowModal(true);
  };

  const calcularIMC = (peso?: number, altura?: number) => {
    if (!peso || !altura) return null;
    const imc = peso / ((altura / 100) ** 2);
    return imc.toFixed(1);
  };

  const getFrecuenciaLabel = (dias: number) => {
    const labels: { [key: number]: string } = {
      1: 'Diario',
      3: 'Seguimiento intensivo',
      7: 'Semanal',
      14: 'Quincenal',
      30: 'Mensual',
      60: 'Bimestral',
      90: 'Trimestral'
    };
    return labels[dias] || `Cada ${dias} días`;
  };

  if (loading) {
    return <div className="loading">Cargando pacientes...</div>;
  }

  return (
    <div className="pacientes-container">
      <div className="header-section">
        <h1>Gestión de Pacientes</h1>
        <button className="btn btn-primary" onClick={handleOpenModal}>
          + Nuevo Paciente
        </button>
      </div>

      <div className="pacientes-grid">
        {pacientes.map(paciente => (
          <div key={paciente.id} className="paciente-card">
            <div className="paciente-header">
              <h3>{paciente.nombre}</h3>
              <div className="paciente-actions">
                <button className="btn-icon" onClick={() => handleEdit(paciente)}>✏️</button>
                <button className="btn-icon" onClick={() => handleDelete(paciente.id)}>🗑️</button>
              </div>
            </div>
            <div className="paciente-info">
              <p><strong>Teléfono:</strong> {paciente.telefono}</p>
              {paciente.email && <p><strong>Email:</strong> {paciente.email}</p>}

              {(paciente.peso_actual || paciente.altura) && (
                <div className="stats-section">
                  {paciente.peso_actual && <p><strong>Peso:</strong> {paciente.peso_actual} kg</p>}
                  {paciente.peso_meta && <p><strong>Peso meta:</strong> {paciente.peso_meta} kg</p>}
                  {paciente.altura && <p><strong>Altura:</strong> {paciente.altura} cm</p>}
                  {calcularIMC(paciente.peso_actual, paciente.altura) && (
                    <p><strong>IMC:</strong> {calcularIMC(paciente.peso_actual, paciente.altura)}</p>
                  )}
                </div>
              )}

              {paciente.objetivo && (
                <p><strong>Objetivo:</strong> {paciente.objetivo}</p>
              )}

              <div className="notificaciones-section">
                <div className="frecuencia-info">
                  <span className="frecuencia-icon">📅</span>
                  <div className="frecuencia-text">
                    <strong>Recordatorios cada {paciente.frecuencia_seguimiento || 7} días</strong>
                    <span className="frecuencia-label">
                      {getFrecuenciaLabel(paciente.frecuencia_seguimiento || 7)}
                    </span>
                  </div>
                </div>

                <div className="notificaciones-status">
                  <span className="label">Estado:</span>
                  <span className={`badge ${paciente.recordatorios_activos ? 'badge-active' : 'badge-inactive'}`}>
                    {paciente.recordatorios_activos ? '✓ Activas' : '✗ Desactivadas'}
                  </span>
                  <button
                    className={`btn-toggle ${paciente.recordatorios_activos ? 'btn-deactivate' : 'btn-activate'}`}
                    onClick={(e) => {
                      e.stopPropagation();
                      toggleNotificaciones(paciente.id, !paciente.recordatorios_activos);
                    }}
                    title={paciente.recordatorios_activos ? 'Desactivar notificaciones' : 'Activar notificaciones'}
                  >
                    {paciente.recordatorios_activos ? '🔕 Desactivar' : '🔔 Activar'}
                  </button>
                </div>

                {paciente.recordatorios_activos && (
                  <div className="notificaciones-detalle">
                    <small>
                      ℹ️ Este paciente recibe: recordatorios de citas 24h antes,
                      seguimiento cada {paciente.frecuencia_seguimiento || 7} días,
                      y check-ins semanales los lunes
                    </small>
                  </div>
                )}
              </div>

              {paciente.condiciones_medicas && (
                <p className="condiciones"><strong>Condiciones:</strong> {
                  Array.isArray(paciente.condiciones_medicas)
                    ? paciente.condiciones_medicas.join(', ')
                    : paciente.condiciones_medicas
                }</p>
              )}

              {paciente.alergias && (
                <p className="alergias"><strong>Alergias:</strong> {
                  Array.isArray(paciente.alergias)
                    ? paciente.alergias.join(', ')
                    : paciente.alergias
                }</p>
              )}
            </div>
          </div>
        ))}
      </div>

      {pacientes.length === 0 && (
        <div className="empty-state">
          <p>No hay pacientes registrados</p>
          <button className="btn btn-primary" onClick={handleOpenModal}>
            Agregar primer paciente
          </button>
        </div>
      )}

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>{editingId ? 'Editar Paciente' : 'Nuevo Paciente'}</h2>
              <button className="btn-close" onClick={() => setShowModal(false)}>×</button>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="form-grid">
                <div className="form-group">
                  <label>Nombre completo *</label>
                  <input
                    type="text"
                    required
                    value={formData.nombre}
                    onChange={(e) => setFormData({...formData, nombre: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label>Teléfono (WhatsApp) *</label>
                  <input
                    type="tel"
                    required
                    placeholder="+52 123 456 7890"
                    value={formData.telefono}
                    onChange={(e) => setFormData({...formData, telefono: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label>Email</label>
                  <input
                    type="email"
                    value={formData.email}
                    onChange={(e) => setFormData({...formData, email: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label>Fecha de nacimiento</label>
                  <input
                    type="date"
                    value={formData.fecha_nacimiento}
                    onChange={(e) => setFormData({...formData, fecha_nacimiento: e.target.value})}
                  />
                </div>

                <div className="form-group">
                  <label>Peso actual (kg)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={formData.peso_actual || ''}
                    onChange={(e) => setFormData({...formData, peso_actual: parseFloat(e.target.value) || undefined})}
                  />
                </div>

                <div className="form-group">
                  <label>Peso meta (kg)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={formData.peso_meta || ''}
                    onChange={(e) => setFormData({...formData, peso_meta: parseFloat(e.target.value) || undefined})}
                  />
                </div>

                <div className="form-group">
                  <label>Altura (cm)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={formData.altura || ''}
                    onChange={(e) => setFormData({...formData, altura: parseFloat(e.target.value) || undefined})}
                  />
                </div>

                <div className="form-group full-width">
                  <label>📅 Frecuencia de recordatorios automáticos</label>
                  <p className="field-description">
                    Define cada cuántos días quieres que el sistema envíe recordatorios de seguimiento a este paciente
                  </p>

                  <div className="frecuencia-options">
                    <button
                      type="button"
                      className={`frecuencia-btn ${formData.frecuencia_seguimiento === 3 ? 'active' : ''}`}
                      onClick={() => setFormData({...formData, frecuencia_seguimiento: 3})}
                    >
                      Cada 3 días
                      <span className="frecuencia-desc">Seguimiento intensivo</span>
                    </button>

                    <button
                      type="button"
                      className={`frecuencia-btn ${formData.frecuencia_seguimiento === 7 ? 'active' : ''}`}
                      onClick={() => setFormData({...formData, frecuencia_seguimiento: 7})}
                    >
                      Cada 7 días
                      <span className="frecuencia-desc">Semanal (recomendado)</span>
                    </button>

                    <button
                      type="button"
                      className={`frecuencia-btn ${formData.frecuencia_seguimiento === 14 ? 'active' : ''}`}
                      onClick={() => setFormData({...formData, frecuencia_seguimiento: 14})}
                    >
                      Cada 14 días
                      <span className="frecuencia-desc">Quincenal</span>
                    </button>

                    <button
                      type="button"
                      className={`frecuencia-btn ${formData.frecuencia_seguimiento === 30 ? 'active' : ''}`}
                      onClick={() => setFormData({...formData, frecuencia_seguimiento: 30})}
                    >
                      Cada 30 días
                      <span className="frecuencia-desc">Mensual</span>
                    </button>
                  </div>

                  <div className="frecuencia-custom">
                    <label>O especifica días personalizados:</label>
                    <div className="custom-input-group">
                      <input
                        type="number"
                        min="1"
                        max="365"
                        value={formData.frecuencia_seguimiento || 7}
                        onChange={(e) => setFormData({...formData, frecuencia_seguimiento: parseInt(e.target.value) || 7})}
                        className="custom-days-input"
                      />
                      <span className="input-suffix">días</span>
                    </div>
                  </div>

                  {formData.frecuencia_seguimiento && (
                    <div className="frecuencia-preview">
                      <strong>⏰ Recordatorios:</strong> Se enviará un mensaje cada {formData.frecuencia_seguimiento} día{formData.frecuencia_seguimiento !== 1 ? 's' : ''} después de la última consulta
                    </div>
                  )}
                </div>

                <div className="form-group full-width">
                  <label>Objetivo nutricional</label>
                  <textarea
                    rows={2}
                    value={formData.objetivo_nutricional}
                    onChange={(e) => setFormData({...formData, objetivo_nutricional: e.target.value})}
                  />
                </div>

                <div className="form-group full-width">
                  <label>Condiciones médicas</label>
                  <textarea
                    rows={2}
                    value={formData.condiciones_medicas}
                    onChange={(e) => setFormData({...formData, condiciones_medicas: e.target.value})}
                  />
                </div>

                <div className="form-group full-width">
                  <label>Alergias</label>
                  <textarea
                    rows={2}
                    value={formData.alergias}
                    onChange={(e) => setFormData({...formData, alergias: e.target.value})}
                  />
                </div>
              </div>

              <div className="modal-actions">
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>
                  Cancelar
                </button>
                <button type="submit" className="btn btn-primary">
                  {editingId ? 'Guardar cambios' : 'Crear paciente'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Pacientes;
