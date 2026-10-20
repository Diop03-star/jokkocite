import Placeholder from '../../components/Placeholder'
import { fr } from '../../i18n/fr'

export default function Dashboard() {
  return (
    <>
      <h1 style={{ fontSize: '1.8rem' }}>{fr.nav.dashboard}</h1>
      <Placeholder title="indicateurs, barres par catégorie, délai par quartier, urgences" phase={5} />
    </>
  )
}
