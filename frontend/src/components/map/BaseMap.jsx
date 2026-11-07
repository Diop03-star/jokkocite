import 'leaflet/dist/leaflet.css'
import { useEffect } from 'react'
import { MapContainer, TileLayer, useMap, useMapEvents } from 'react-leaflet'
import { DAKAR } from '../../utils/geo'

/**
 * Carte OpenStreetMap (gratuite, sans clé).
 * `points` : positions [lat, lng] à faire tenir à l'écran au premier affichage.
 * `onMapClick` : appelé quand on touche la carte ailleurs que sur une pastille (ex. fermer la fiche).
 */
export default function BaseMap({ points = [], children, zoom = 14, className = '', style, onMapClick, ...props }) {
  // Le cadre est positionné ; la carte le remplit (Leaflet impose `position: relative` à son conteneur).
  return (
    <div className={`base-map ${className}`} style={style}>
      <MapContainer center={DAKAR} zoom={zoom} style={{ width: '100%', height: '100%' }} {...props}>
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          maxZoom={19}
        />
        <FitPoints points={points} />
        {onMapClick && <MapClick onClick={onMapClick} />}
        {children}
      </MapContainer>
    </div>
  )
}

/** Recadre la carte une seule fois, quand les premiers points arrivent. */
function FitPoints({ points }) {
  const map = useMap()
  const ready = points.length > 0
  useEffect(() => {
    if (!ready) return
    // La carte peut être créée avant que son cadre ait sa vraie taille : sans
    // `invalidateSize`, Leaflet calcule le zoom sur un cadre vide et zoome au maximum.
    const fit = () => {
      map.invalidateSize()
      if (points.length === 1) map.setView(points[0], 16)
      else map.fitBounds(points, { padding: [40, 40], maxZoom: 16 })
    }
    const frame = requestAnimationFrame(fit)
    return () => cancelAnimationFrame(frame)
    // Volontairement une seule fois : on ne recadre pas à chaque filtre ou clic.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ready, map])
  return null
}

/** Un toucher sur le fond de carte (les pastilles, elles, ne remontent pas jusqu'ici). */
function MapClick({ onClick }) {
  useMapEvents({ click: onClick })
  return null
}
