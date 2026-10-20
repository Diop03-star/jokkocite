import Placeholder from '../../components/Placeholder'
import { fr } from '../../i18n/fr'

export default function AgentMap() {
  return (
    <>
      <h1 style={{ fontSize: '1.8rem' }}>{fr.nav.agentMap}</h1>
      <Placeholder title="carte agent, retards, zones de regroupement, affectation par zone" phase={4} />
    </>
  )
}
