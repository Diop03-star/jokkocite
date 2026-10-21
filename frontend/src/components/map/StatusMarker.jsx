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
  const icon = useMemo(
    () =>
      L.divIcon({
        className: '',
        html: `<span class="pin pin-${status}${overdue ? ' pin-overdue' : ''}${selected ? ' pin-selected' : ''}">${SYMBOLS[status]}</span>`,
        iconSize: [36, 36],
        iconAnchor: [18, 18],
      }),
    [status, overdue, selected],
  )

  return (
    <Marker
      position={[report.latitude, report.longitude]}
      icon={icon}
      title={`${report.title} · ${fr.publicStatus[status]}${overdue ? ` · ${fr.agent.overdue}` : ''}`}
      alt={report.title}
      keyboard
      zIndexOffset={selected ? 1000 : 0}
      eventHandlers={{ click: () => onSelect?.(report) }}
    />
  )
}
