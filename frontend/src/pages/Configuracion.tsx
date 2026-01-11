import { useState, useEffect } from 'react';
import api from '../api/axios';
import './Configuracion.css';

interface GoogleCalendarStatus {
  connected: boolean;
  user?: string;
  scopes?: string[];
  message: string;
}

function Configuracion() {
  const [calendarStatus, setCalendarStatus] = useState<GoogleCalendarStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [conectando, setConectando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    cargarEstado();
  }, []);

  const cargarEstado = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await api.get('/google/status');
      setCalendarStatus(response.data);
    } catch (error) {
      console.error('Error al cargar estado de Google Calendar:', error);
      setError('Error al cargar el estado de Google Calendar');
    } finally {
      setLoading(false);
    }
  };

  const conectarGoogleCalendar = async () => {
    try {
      setConectando(true);
      setError(null);
      const response = await api.get('/google/login');

      // Abrir la URL de autorización en una nueva ventana
      const authUrl = response.data.authorization_url;
      window.open(authUrl, '_blank', 'width=600,height=700');

      // Mensaje para el usuario
      alert('Se abrió una ventana para autorizar el acceso a Google Calendar. Una vez autorizado, cierra esta ventana y recarga esta página.');

    } catch (error) {
      console.error('Error al conectar Google Calendar:', error);
      setError('Error al iniciar conexión con Google Calendar');
    } finally {
      setConectando(false);
    }
  };

  const desconectarGoogleCalendar = async () => {
    if (!confirm('¿Estás seguro de desconectar Google Calendar?')) return;

    try {
      setConectando(true);
      setError(null);
      await api.post('/google/disconnect');
      alert('Google Calendar desconectado exitosamente');
      cargarEstado();
    } catch (error) {
      console.error('Error al desconectar Google Calendar:', error);
      setError('Error al desconectar Google Calendar');
    } finally {
      setConectando(false);
    }
  };

  const probarDisponibilidad = async () => {
    try {
      setError(null);
      const response = await api.get('/calendar/test-disponibilidad-semana');

      alert(
        `Disponibilidad de la próxima semana:\n\n` +
        `📅 Periodo: ${response.data.periodo}\n` +
        `✅ Slots disponibles: ${response.data.disponibles}\n` +
        `❌ Slots ocupados: ${response.data.ocupados}\n` +
        `📊 Total: ${response.data.total_slots}\n\n` +
        `${response.data.nota}`
      );
    } catch (error) {
      console.error('Error al probar disponibilidad:', error);
      setError('Error al obtener disponibilidad');
    }
  };

  if (loading) {
    return <div className="loading">Cargando configuración...</div>;
  }

  return (
    <div className="configuracion-container">
      <h1>Configuración</h1>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {/* Sección de Google Calendar */}
      <div className="config-section">
        <div className="section-header">
          <div className="section-icon">📅</div>
          <div>
            <h2>Google Calendar</h2>
            <p className="section-description">
              Conecta tu cuenta de Google Calendar para sincronizar citas automáticamente
            </p>
          </div>
        </div>

        <div className="section-content">
          {calendarStatus?.connected ? (
            // Estado: Conectado
            <div className="calendar-connected">
              <div className="status-badge connected">
                ✓ Conectado
              </div>

              <div className="connection-info">
                <div className="info-item">
                  <span className="info-label">Cuenta:</span>
                  <span className="info-value">{calendarStatus.user}</span>
                </div>

                <div className="info-item">
                  <span className="info-label">Permisos:</span>
                  <span className="info-value">
                    {calendarStatus.scopes?.includes('https://www.googleapis.com/auth/calendar')
                      ? 'Acceso a calendario completo'
                      : 'Permisos limitados'}
                  </span>
                </div>

                <div className="info-item">
                  <span className="info-label">Estado:</span>
                  <span className="info-value success">Activo</span>
                </div>
              </div>

              <div className="action-buttons">
                <button
                  className="btn btn-secondary"
                  onClick={probarDisponibilidad}
                >
                  Probar Disponibilidad
                </button>

                <button
                  className="btn btn-danger"
                  onClick={desconectarGoogleCalendar}
                  disabled={conectando}
                >
                  {conectando ? 'Desconectando...' : 'Desconectar'}
                </button>
              </div>

              <div className="info-box success">
                <strong>¡Conexión activa!</strong>
                <p>Las citas que crees se sincronizarán automáticamente con tu Google Calendar.</p>
              </div>
            </div>
          ) : (
            // Estado: No conectado
            <div className="calendar-disconnected">
              <div className="status-badge disconnected">
                ✗ No conectado
              </div>

              <div className="info-box warning">
                <strong>Google Calendar no está conectado</strong>
                <p>
                  Al conectar Google Calendar, podrás:
                </p>
                <ul>
                  <li>Ver tu disponibilidad real en tiempo real</li>
                  <li>Crear citas que se sincronizan automáticamente</li>
                  <li>Evitar conflictos de horarios</li>
                  <li>Recibir notificaciones en Google Calendar</li>
                </ul>
              </div>

              <button
                className="btn btn-primary btn-large"
                onClick={conectarGoogleCalendar}
                disabled={conectando}
              >
                {conectando ? 'Conectando...' : '🔗 Conectar Google Calendar'}
              </button>

              <div className="help-text">
                <small>
                  Al conectar, se abrirá una ventana de Google para autorizar el acceso.
                  Asegúrate de permitir ventanas emergentes en tu navegador.
                </small>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Sección de Información del Sistema */}
      <div className="config-section">
        <div className="section-header">
          <div className="section-icon">ℹ️</div>
          <div>
            <h2>Información del Sistema</h2>
            <p className="section-description">
              Detalles sobre el sistema de gestión nutricional
            </p>
          </div>
        </div>

        <div className="section-content">
          <div className="system-info">
            <div className="info-item">
              <span className="info-label">Versión:</span>
              <span className="info-value">1.0.0</span>
            </div>

            <div className="info-item">
              <span className="info-label">Backend:</span>
              <span className="info-value">FastAPI + Python</span>
            </div>

            <div className="info-item">
              <span className="info-label">Frontend:</span>
              <span className="info-value">React + TypeScript</span>
            </div>

            <div className="info-item">
              <span className="info-label">Base de datos:</span>
              <span className="info-value">PostgreSQL</span>
            </div>

            <div className="info-item">
              <span className="info-label">IA:</span>
              <span className="info-value">OpenAI GPT-4o-mini</span>
            </div>

            <div className="info-item">
              <span className="info-label">WhatsApp:</span>
              <span className="info-value">Twilio API</span>
            </div>
          </div>
        </div>
      </div>

      {/* Sección de Zona Horaria */}
      <div className="config-section">
        <div className="section-header">
          <div className="section-icon">🌍</div>
          <div>
            <h2>Zona Horaria</h2>
            <p className="section-description">
              Configuración regional del sistema
            </p>
          </div>
        </div>

        <div className="section-content">
          <div className="info-item">
            <span className="info-label">Zona horaria actual:</span>
            <span className="info-value">America/Mexico_City (GMT-6)</span>
          </div>

          <div className="info-item">
            <span className="info-label">Hora del servidor:</span>
            <span className="info-value">{new Date().toLocaleString('es-MX')}</span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Configuracion;
