import { Link } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { fr } from '../i18n/fr'
import { ListIcon, UserIcon } from './Icons'

/** En-tête avec le logo ; à droite, un lien selon l'état de connexion. */
export default function CitizenHeader({ right }) {
  const { user } = useAuth()

  const defaultRight = user ? (
    <Link to={user.role === 'citizen' ? '/mes-signalements' : '/mairie'} className="header-pill header-pill-filled">
      <ListIcon size={18} />
      {user.role === 'citizen' ? fr.nav.myReports : fr.nav.agentSpace}
    </Link>
  ) : (
    <Link to="/suivi" className="header-pill">
      <UserIcon size={18} />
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
