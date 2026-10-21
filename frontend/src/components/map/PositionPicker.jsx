import L from 'leaflet'
import { useEffect, useMemo } from 'react'
import { Marker, useMap } from 'react-leaflet'
import BaseMap from './BaseMap'

const PIN = L.divIcon({
  className: '',
  html: '<span class="pin pin-draggable" aria-hidden="true">!</span>',
  iconSize: [36, 36],
  iconAnchor: [18, 18],
})

/**
 * Mini-carte du formulaire « Signaler » : la pastille se déplace au doigt
 * pour corriger la position (GPS imprécis ou indisponible).
 */
export default function PositionPicker({ position, onMove, label }) {
  const handlers = useMemo(
    () => ({
      dragend: (event) => {
        const { lat, lng } = event.target.getLatLng()
        onMove(lat, lng)
      },
    }),
    [onMove],
  )

  return (
    <div style={{ position: 'relative', height: 180, borderRadius: 'var(--radius-sm)', overflow: 'hidden' }}>
      <BaseMap zoom={16} scrollWheelZoom={false} attributionControl={false}>
        {position && (
          <>
            <Marker position={[position.lat, position.lng]} icon={PIN} draggable eventHandlers={handlers} title={label} />
            <FollowPosition position={position} />
          </>
        )}
      </BaseMap>
      <span
        className="card"
        style={{ position: 'absolute', zIndex: 500, left: 8, bottom: 8, padding: '6px 10px', fontWeight: 700, fontSize: '0.85rem' }}
        role="status"
      >
        {label}
      </span>
    </div>
  )
}

/** Garde la pastille visible quand la position change (GPS trouvé, quartier choisi…). */
function FollowPosition({ position }) {
  const map = useMap()
  useEffect(() => {
    map.panTo([position.lat, position.lng])
  }, [map, position.lat, position.lng])
  return null
}
