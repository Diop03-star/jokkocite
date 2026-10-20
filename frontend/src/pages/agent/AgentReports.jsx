import { PriorityBadge } from '../../components/Badges'
import Placeholder from '../../components/Placeholder'
import { fr } from '../../i18n/fr'

export default function AgentReports() {
  return (
    <>
      <h1 style={{ fontSize: '1.8rem', marginBottom: 16 }}>{fr.nav.agentReports}</h1>
      <div style={{ display: 'flex', gap: 8 }}>
        {Object.keys(fr.priority).map((p) => (
          <PriorityBadge key={p} priority={p} />
        ))}
      </div>
      <Placeholder title="tableau des signalements, filtres, détail, affectation, photo de preuve" phase={3} />
    </>
  )
}
