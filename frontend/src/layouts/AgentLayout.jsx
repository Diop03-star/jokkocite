import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { useLogout } from '../auth/useLogout'
import { fr } from '../i18n/fr'

/** Mise en page bureau pour les agents et l'administrateur. */
export default function AgentLayout() {
  const { user } = useAuth()
  const logout = useLogout()

  return (
    <div className="agent-shell">
      <nav className="sidebar" aria-label="Espace mairie">
        <span className="logo">{fr.appName}</span>
        <p className="sidebar-subtitle">{fr.nav.agentSpace}</p>
        <NavLink to="/mairie" end>
          {fr.nav.agentReports}
        </NavLink>
        <NavLink to="/mairie/carte">{fr.nav.agentMap}</NavLink>
        <NavLink to="/mairie/tableau-de-bord">{fr.nav.dashboard}</NavLink>
        <div className="sidebar-spacer" />
        <p className="sidebar-subtitle" style={{ margin: 0 }}>
          {user?.full_name}
        </p>
        <button
          type="button"
          className="btn btn-soft"
          onClick={logout}
        >
          {fr.nav.logout}
        </button>
      </nav>
      <main className="agent-main">
        <Outlet />
      </main>
    </div>
  )
}
