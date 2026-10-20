import { Link } from 'react-router-dom'
import { useAuth } from '../../auth/AuthContext'
import Placeholder from '../../components/Placeholder'

export default function NewReport() {
  const { user } = useAuth()
  return (
    <div style={{ padding: '0 20px 20px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 12 }}>
        <Link to="/">Annuler</Link>
        <span className="muted">Connecté : {user?.full_name.split(' ')[0]}</span>
      </div>
      <Placeholder title="catégorie, description, position GPS, repère, photo obligatoire" phase={2} />
    </div>
  )
}
