import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../../auth/AuthContext'
import Placeholder from '../../components/Placeholder'
import { fr } from '../../i18n/fr'

// Accès rapide de développement, en attendant la vraie connexion (phase 2).
// N'apparaît qu'en local (npm run dev), jamais dans la version déployée.
const DEV_USERS = {
  citizen: { id: 0, full_name: 'Awa Diop', role: 'citizen' },
  agent: { id: 0, full_name: 'Moussa Ndiaye', role: 'agent' },
}

export default function Login() {
  const { signIn } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  function enterAs(role) {
    signIn({ user: DEV_USERS[role], access: null })
    navigate(role === 'agent' ? '/mairie' : location.state?.from || '/mes-signalements')
  }

  return (
    <div style={{ padding: '0 20px 20px' }}>
      <h1 style={{ fontSize: '1.6rem', marginBottom: 8 }}>{fr.nav.login}</h1>
      <Placeholder title="connexion par téléphone et mot de passe" phase={2}>
        <p style={{ marginTop: 12 }}>
          <Link to="/inscription">{fr.nav.register}</Link>
        </p>
      </Placeholder>

      {import.meta.env.DEV && (
        <div className="card" style={{ marginTop: 8, display: 'grid', gap: 10 }}>
          <p className="eyebrow" style={{ margin: 0 }}>
            Mode développement
          </p>
          <button type="button" className="btn btn-outline" onClick={() => enterAs('citizen')}>
            Entrer comme citoyen
          </button>
          <button type="button" className="btn btn-outline" onClick={() => enterAs('agent')}>
            Entrer comme agent
          </button>
        </div>
      )}
    </div>
  )
}
