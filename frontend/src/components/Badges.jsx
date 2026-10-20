import { fr } from '../i18n/fr'
import { toPublicStatus } from '../utils/status'

// Chaque statut a une couleur ET un symbole (accessibilité).
const PUBLIC_STATUS = {
  pending: { symbol: '!', className: 'badge-pending' },
  progress: { symbol: '…', className: 'badge-progress' },
  resolved: { symbol: '✓', className: 'badge-resolved' },
}

/** Badge pour la carte publique : 3 statuts. */
export function PublicStatusBadge({ status }) {
  const key = toPublicStatus(status)
  const { symbol, className } = PUBLIC_STATUS[key]
  return (
    <span className={`badge ${className}`}>
      <span aria-hidden="true">{symbol}</span> {fr.publicStatus[key]}
    </span>
  )
}

/**
 * Badge à 4 statuts.
 * labels : fr.status (agent, par défaut) ou fr.citizenStatus (« Reçu », « ✓ Réglé »…).
 */
export function StatusBadge({ status, labels = fr.status }) {
  const { className } = PUBLIC_STATUS[toPublicStatus(status)]
  return <span className={`badge ${className}`}>{labels[status]}</span>
}

const PRIORITY_CLASS = { high: 'badge-pending', medium: 'badge-progress', low: 'badge-resolved' }

export function PriorityBadge({ priority }) {
  return <span className={`badge ${PRIORITY_CLASS[priority]}`}>{fr.priority[priority]}</span>
}
