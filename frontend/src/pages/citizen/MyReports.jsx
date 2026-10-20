import { Link } from 'react-router-dom'
import { useAuth } from '../../auth/AuthContext'
import { StatusBadge } from '../../components/Badges'
import Placeholder from '../../components/Placeholder'
import { fr } from '../../i18n/fr'

export default function MyReports() {
  const { user } = useAuth()
  return (
    <div style={{ padding: '0 20px 20px', display: 'grid', gap: 16 }}>
      <h1 style={{ fontSize: '1.6rem' }}>Bonjour, {user?.full_name.split(' ')[0]}</h1>
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
        {Object.keys(fr.status).map((status) => (
          <StatusBadge key={status} status={status} />
        ))}
      </div>
      <Placeholder title="liste de mes signalements et barre de progression en 4 étapes" phase={2} />
      <Link to="/signaler" className="btn btn-primary btn-block">
        + Nouveau signalement
      </Link>
    </div>
  )
}
