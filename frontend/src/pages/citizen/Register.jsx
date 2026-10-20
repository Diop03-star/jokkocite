import Placeholder from '../../components/Placeholder'
import { fr } from '../../i18n/fr'

export default function Register() {
  return (
    <div style={{ padding: '0 20px 20px' }}>
      <h1 style={{ fontSize: '1.6rem' }}>{fr.nav.register}</h1>
      <Placeholder title="prénom et nom, téléphone, mot de passe, code SMS" phase={2} />
    </div>
  )
}
