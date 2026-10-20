import { Link, useParams } from 'react-router-dom'
import Placeholder from '../../components/Placeholder'

/** Dossier d'un signalement, avec l'avant / après une fois réglé. */
export default function ReportDetail() {
  const { id } = useParams()
  return (
    <div style={{ padding: '0 20px 20px' }}>
      <Link to="/">← Carte</Link>
      <Placeholder title={`dossier n° ${id} : historique, avant / après, « Confirmer » ou « Toujours là »`} phase={4} />
    </div>
  )
}
