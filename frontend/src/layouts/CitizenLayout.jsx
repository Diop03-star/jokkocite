import { Link, Outlet } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { fr } from '../i18n/fr'

/** Mise en page mobile pour les écrans citoyens. */
export default function CitizenLayout() {
  const { user } = useAuth()
  return (
    <div className="citizen-shell">
      <header className="citizen-header">
        <Link to="/" className="logo">
          {fr.appName}
        </Link>
        {user ? (
          <Link to="/mes-signalements" className="muted">
            {fr.nav.myReports}
          </Link>
        ) : (
          <Link to="/connexion" className="muted">
            {fr.nav.login}
          </Link>
        )}
      </header>
      <main className="citizen-main">
        <Outlet />
      </main>
    </div>
  )
}
