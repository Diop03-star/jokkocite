import L from 'leaflet'
import { useMemo } from 'react'
import { Marker } from 'react-leaflet'
import { fr } from '../../i18n/fr'
import { toPublicStatus } from '../../utils/status'

const SYMBOLS = { pending: '!', progress: '…', resolved: '✓' }

/**
 * Pastille de statut : la couleur n'est jamais seule, le symbole l'accompagne.
 * `overdue` ajoute l'anneau rouge (carte agent uniquement).
 */
export default function StatusMarker({ report, selected = false, overdue = false, onSelect }) {
  const status = toPublicStatus(report.status)
  // 🤝 Un habitant s'en occupe (« Je m'en occupe », 48 h) : petit badge sur la pastille.
  // Carte publique : `claim` (à jour après un clic) ; carte agent : `citizen_claim`.
  const claimed =
    status !== 'resolved' && Boolean(report.claim !== undefined ? report.claim : report.citizen_claim || report.claimed)
  const icon = useMemo(
    () =>
      L.divIcon({
        className: '',
        html: `<span class="pin pin-${status}${overdue ? ' pin-overdue' : ''}${selected ? ' pin-selected' : ''}">${SYMBOLS[status]}${
          claimed ? '<span class="pin-claim" aria-hidden="true">🤝</span>' : ''
        }</span>`,
        iconSize: [36, 36],
        iconAnchor: [18, 18],
      }),
    [status, overdue, selected, claimed],
  )

  return (
    <Marker
      position={[report.latitude, report.longitude]}
      icon={icon}
      title={`${report.title} · ${fr.publicStatus[status]}${claimed ? ` · ${fr.map.claimedShort}` : ''}${overdue ? ` · ${fr.agent.overdue}` : ''}`}
      alt={report.title}
      keyboard
      zIndexOffset={selected ? 1000 : 0}
      eventHandlers={{ click: () => onSelect?.(report) }}
    />
  )
}
