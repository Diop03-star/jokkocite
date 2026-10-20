import { Link } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { fr } from '../i18n/fr'

/** En-tête avec le logo ; à droite, un lien selon l'état de connexion. */
export default function CitizenHeader({ right }) {
  const { user } = useAuth()

  const defaultRight = user ? (
    <Link to={user.role === 'citizen' ? '/mes-signalements' : '/mairie'} className="muted">
      {user.role === 'citizen' ? fr.nav.myReports : fr.nav.agentSpace}
    </Link>
  ) : (
    <Link to="/connexion" className="muted">
      {fr.nav.login}
    </Link>
  )

  return (
    <header className="citizen-header">
      <Link to="/" className="logo">
        {fr.appName}
      </Link>
      {right === undefined ? defaultRight : right}
    </header>
  )
}
