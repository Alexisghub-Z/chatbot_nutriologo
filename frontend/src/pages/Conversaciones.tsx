import { useState, useEffect } from 'react';
import api from '../api/axios';
import { Paciente } from '../types';
import './Conversaciones.css';

interface Mensaje {
  id: string;
  paciente_id: string;
  mensaje: string;
  es_de_paciente: boolean;
  fecha_hora: string;
  plataforma: string;
}

function Conversaciones() {
  const [pacientes, setPacientes] = useState<Paciente[]>([]);
  const [mensajes, setMensajes] = useState<Mensaje[]>([]);
  const [pacienteSeleccionado, setPacienteSeleccionado] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [nuevoMensaje, setNuevoMensaje] = useState('');
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    cargarPacientes();
  }, []);

  useEffect(() => {
    if (pacienteSeleccionado) {
      cargarMensajes(pacienteSeleccionado);
    }
  }, [pacienteSeleccionado]);

  const cargarPacientes = async () => {
    try {
      setLoading(true);
      const response = await api.get('/pacientes');
      setPacientes(response.data);
      if (response.data.length > 0) {
        setPacienteSeleccionado(response.data[0].id);
      }
    } catch (error) {
      console.error('Error al cargar pacientes:', error);
      alert('Error al cargar pacientes');
    } finally {
      setLoading(false);
    }
  };

  const cargarMensajes = async (pacienteId: string) => {
    try {
      const response = await api.get(`/mensajes/${pacienteId}`);
      setMensajes(response.data);
    } catch (error) {
      console.error('Error al cargar mensajes:', error);
      setMensajes([]);
    }
  };

  const enviarMensaje = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!nuevoMensaje.trim() || !pacienteSeleccionado || enviando) return;

    try {
      setEnviando(true);
      await api.post('/chatbot/simular-conversacion', {
        paciente_id: pacienteSeleccionado,
        mensaje: nuevoMensaje
      });
      setNuevoMensaje('');
      cargarMensajes(pacienteSeleccionado);
    } catch (error) {
      console.error('Error al enviar mensaje:', error);
      alert('Error al enviar mensaje');
    } finally {
      setEnviando(false);
    }
  };

  const formatFecha = (fechaStr: string) => {
    const fecha = new Date(fechaStr);
    return fecha.toLocaleString('es-MX', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getPacienteActual = () => {
    return pacientes.find(p => p.id === pacienteSeleccionado);
  };

  if (loading) {
    return <div className="loading">Cargando conversaciones...</div>;
  }

  if (pacientes.length === 0) {
    return (
      <div className="empty-state">
        <p>No hay pacientes registrados</p>
        <p className="text-muted">Primero debes agregar pacientes para ver las conversaciones</p>
      </div>
    );
  }

  return (
    <div className="conversaciones-container">
      <div className="conversaciones-layout">
        <div className="pacientes-sidebar">
          <h2>Pacientes</h2>
          <div className="pacientes-list">
            {pacientes.map(paciente => (
              <div
                key={paciente.id}
                className={`paciente-item ${pacienteSeleccionado === paciente.id ? 'active' : ''}`}
                onClick={() => setPacienteSeleccionado(paciente.id)}
              >
                <div className="paciente-avatar">
                  {paciente.nombre.charAt(0).toUpperCase()}
                </div>
                <div className="paciente-info">
                  <div className="paciente-nombre">{paciente.nombre}</div>
                  <div className="paciente-telefono">{paciente.telefono}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="chat-area">
          {pacienteSeleccionado ? (
            <>
              <div className="chat-header">
                <div className="paciente-avatar-large">
                  {getPacienteActual()?.nombre.charAt(0).toUpperCase()}
                </div>
                <div className="chat-header-info">
                  <h2>{getPacienteActual()?.nombre}</h2>
                  <p>{getPacienteActual()?.telefono}</p>
                </div>
              </div>

              <div className="mensajes-container">
                {mensajes.length === 0 ? (
                  <div className="no-mensajes">
                    <p>No hay mensajes aún</p>
                    <p className="text-muted">Inicia la conversación enviando un mensaje</p>
                  </div>
                ) : (
                  mensajes.map(mensaje => (
                    <div
                      key={mensaje.id}
                      className={`mensaje ${mensaje.es_de_paciente ? 'paciente' : 'nutriologo'}`}
                    >
                      <div className="mensaje-content">
                        <p>{mensaje.mensaje}</p>
                        <div className="mensaje-meta">
                          <span className="mensaje-fecha">{formatFecha(mensaje.fecha_hora)}</span>
                          {!mensaje.es_de_paciente && (
                            <span className="mensaje-plataforma">{mensaje.plataforma}</span>
                          )}
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>

              <form className="mensaje-input-form" onSubmit={enviarMensaje}>
                <input
                  type="text"
                  className="mensaje-input"
                  placeholder="Escribe un mensaje..."
                  value={nuevoMensaje}
                  onChange={(e) => setNuevoMensaje(e.target.value)}
                  disabled={enviando}
                />
                <button type="submit" className="btn btn-primary" disabled={enviando}>
                  {enviando ? 'Enviando...' : 'Enviar'}
                </button>
              </form>
            </>
          ) : (
            <div className="no-seleccion">
              <p>Selecciona un paciente para ver la conversación</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Conversaciones;
