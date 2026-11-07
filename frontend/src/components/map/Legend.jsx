import { fr } from '../../i18n/fr'

/** Légende des statuts (et de l'anneau « en retard » côté agent). */
export default function Legend({ showOverdue = false }) {
  return (
    <div className="map-legend" aria-label="Légende">
      <span style={{ color: 'var(--pending-text)' }}>! {fr.publicStatus.pending}</span>
      <span style={{ color: 'var(--progress-text)' }}>… {fr.publicStatus.progress}</span>
      <span style={{ color: 'var(--resolved-text)' }}>✓ {fr.publicStatus.resolved}</span>
      <span>🤝 {fr.map.claimedShort}</span>
      {showOverdue && <span>◯ {fr.map.overdueRing}</span>}
    </div>
  )
}
