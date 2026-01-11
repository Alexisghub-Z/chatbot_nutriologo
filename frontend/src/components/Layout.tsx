import { Outlet, Link, useNavigate, useLocation } from 'react-router-dom';
import './Layout.css';

interface LayoutProps {
  setIsAuthenticated: (value: boolean) => void;
}

function Layout({ setIsAuthenticated }: LayoutProps) {
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    localStorage.removeItem('token');
    setIsAuthenticated(false);
    navigate('/login');
  };

  const isActive = (path: string) => {
    return location.pathname === path ? 'nav-link active' : 'nav-link';
  };

  return (
    <div className="layout">
      <nav className="navbar">
        <div className="navbar-brand">
          Sistema Nutriólogo
        </div>
        <div className="navbar-menu">
          <Link to="/" className={isActive('/')}>
            Dashboard
          </Link>
          <Link to="/pacientes" className={isActive('/pacientes')}>
            Pacientes
          </Link>
          <Link to="/citas" className={isActive('/citas')}>
            Citas
          </Link>
          <Link to="/consultas" className={isActive('/consultas')}>
            Consultas
          </Link>
          <Link to="/conversaciones" className={isActive('/conversaciones')}>
            Conversaciones
          </Link>
          <Link to="/estadisticas" className={isActive('/estadisticas')}>
            Costos
          </Link>
          <Link to="/configuracion" className={isActive('/configuracion')}>
            Configuración
          </Link>
        </div>
        <button onClick={handleLogout} className="btn btn-outline">
          Cerrar Sesión
        </button>
      </nav>

      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}

export default Layout;
