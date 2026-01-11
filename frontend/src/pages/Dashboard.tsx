import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../api/axios';
import { Paciente, Cita } from '../types';
import './Dashboard.css';

interface Stats {
  total_pacientes: number;
  citas_hoy: number;
  citas_semana: number;
  citas_pendientes: number;
}

function Dashboard() {
  const [stats, setStats] = useState<Stats>({
    total_pacientes: 0,
    citas_hoy: 0,
    citas_semana: 0,
    citas_pendientes: 0
  });
  const [citasProximas, setCitasProximas] = useState<Cita[]>([]);
  const [pacientes, setPacientes] = useState<Paciente[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    cargarDatos();
  }, []);

  const cargarDatos = async () => {
    try {
      setLoading(true);
      const [pacientesRes, citasRes, citasHoyRes, citasSeemanaRes] = await Promise.all([
        api.get('/pacientes'),
        api.get('/citas'),
        api.get('/citas/proximas/hoy'),
        api.get('/citas/proximas/semana')
      ]);

      const pacientesData = pacientesRes.data;
      const citasData = citasRes.data;
      const citasActivas = citasData.filter((c: Cita) =>
        ['programada', 'confirmada'].includes(c.estado)
      );

      const ahora = new Date();
      const proximasCitas = citasActivas
        .filter((c: Cita) => new Date(c.fecha_hora) >= ahora)
        .sort((a: Cita, b: Cita) =>
          new Date(a.fecha_hora).getTime() - new Date(b.fecha_hora).getTime()
        )
        .slice(0, 5);

      setStats({
        total_pacientes: pacientesData.length,
        citas_hoy: citasHoyRes.data.total || 0,
        citas_semana: citasSeemanaRes.data.total || 0,
        citas_pendientes: citasActivas.length
      });

      setCitasProximas(proximasCitas);
      setPacientes(pacientesData);
    } catch (error) {
      console.error('Error al cargar datos:', error);
    } finally {
      setLoading(false);
    }
  };

  const getPacienteNombre = (pacienteId: string) => {
    const paciente = pacientes.find(p => p.id === pacienteId);
    return paciente?.nombre || 'Paciente desconocido';
  };

  const formatFecha = (fechaStr: string) => {
    const fecha = new Date(fechaStr);
    const hoy = new Date();
    const manana = new Date(hoy);
    manana.setDate(manana.getDate() + 1);

    const esHoy = fecha.toDateString() === hoy.toDateString();
    const esManana = fecha.toDateString() === manana.toDateString();

    if (esHoy) {
      return `Hoy a las ${fecha.toLocaleTimeString('es-MX', { hour: '2-digit', minute: '2-digit' })}`;
    } else if (esManana) {
      return `Mañana a las ${fecha.toLocaleTimeString('es-MX', { hour: '2-digit', minute: '2-digit' })}`;
    } else {
      return fecha.toLocaleString('es-MX', {
        weekday: 'short',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      });
    }
  };

  if (loading) {
    return <div className="loading">Cargando dashboard...</div>;
  }

  return (
    <div className="dashboard-container">
      <h1>Dashboard</h1>

      <div className="stats-grid">
        <div className="stat-card primary">
          <div className="stat-icon">👥</div>
          <div className="stat-content">
            <h3>Total Pacientes</h3>
            <p className="stat-number">{stats.total_pacientes}</p>
          </div>
        </div>

        <div className="stat-card secondary">
          <div className="stat-icon">📅</div>
          <div className="stat-content">
            <h3>Citas Hoy</h3>
            <p className="stat-number">{stats.citas_hoy}</p>
          </div>
        </div>

        <div className="stat-card warning">
          <div className="stat-icon">📆</div>
          <div className="stat-content">
            <h3>Citas esta Semana</h3>
            <p className="stat-number">{stats.citas_semana}</p>
          </div>
        </div>

        <div className="stat-card success">
          <div className="stat-icon">⏰</div>
          <div className="stat-content">
            <h3>Citas Pendientes</h3>
            <p className="stat-number">{stats.citas_pendientes}</p>
          </div>
        </div>
      </div>

      <div className="dashboard-sections">
        <div className="section proximas-citas">
          <div className="section-header">
            <h2>Próximas Citas</h2>
            <Link to="/citas" className="btn btn-sm btn-secondary">
              Ver todas
            </Link>
          </div>

          {citasProximas.length === 0 ? (
            <div className="empty-message">
              <p>No hay citas programadas</p>
              <Link to="/citas" className="btn btn-primary">
                Agendar cita
              </Link>
            </div>
          ) : (
            <div className="citas-list">
              {citasProximas.map(cita => (
                <div key={cita.id} className="cita-item">
                  <div className="cita-fecha-badge">
                    <div className="fecha-dia">
                      {new Date(cita.fecha_hora).getDate()}
                    </div>
                    <div className="fecha-mes">
                      {new Date(cita.fecha_hora).toLocaleDateString('es-MX', { month: 'short' })}
                    </div>
                  </div>
                  <div className="cita-detalles">
                    <h4>{getPacienteNombre(cita.paciente_id)}</h4>
                    <p className="cita-hora">{formatFecha(cita.fecha_hora)}</p>
                    <div className="cita-badges">
                      <span className="tipo-badge">{cita.tipo}</span>
                      <span className={`estado-badge ${cita.estado}`}>
                        {cita.estado === 'programada' ? 'Programada' : 'Confirmada'}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="section accesos-rapidos">
          <h2>Accesos Rápidos</h2>
          <div className="quick-links">
            <Link to="/pacientes" className="quick-link">
              <div className="quick-link-icon">👤</div>
              <div className="quick-link-content">
                <h3>Nuevo Paciente</h3>
                <p>Registrar un nuevo paciente</p>
              </div>
            </Link>

            <Link to="/citas" className="quick-link">
              <div className="quick-link-icon">➕</div>
              <div className="quick-link-content">
                <h3>Nueva Cita</h3>
                <p>Agendar una cita</p>
              </div>
            </Link>

            <Link to="/conversaciones" className="quick-link">
              <div className="quick-link-icon">💬</div>
              <div className="quick-link-content">
                <h3>Conversaciones</h3>
                <p>Ver mensajes de WhatsApp</p>
              </div>
            </Link>

            <Link to="/pacientes" className="quick-link">
              <div className="quick-link-icon">📊</div>
              <div className="quick-link-content">
                <h3>Ver Pacientes</h3>
                <p>Gestionar todos los pacientes</p>
              </div>
            </Link>
          </div>
        </div>
      </div>

      <div className="welcome-message">
        <p>Bienvenido al sistema de gestión nutricional</p>
        <p className="subtitle">Administra pacientes, citas y conversaciones desde un solo lugar</p>
      </div>
    </div>
  );
}

export default Dashboard;
