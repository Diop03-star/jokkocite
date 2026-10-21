// Centre de Dakar, utilisé tant qu'il n'y a aucun signalement à afficher.
export const DAKAR = [14.6937, -17.4441]

/** Distance en mètres entre deux points GPS (même formule que le backend). */
export function haversine(lat1, lng1, lat2, lng2) {
  const toRad = (deg) => (deg * Math.PI) / 180
  const a =
    Math.sin(toRad(lat2 - lat1) / 2) ** 2 +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(toRad(lng2 - lng1) / 2) ** 2
  return 2 * 6_371_000 * Math.asin(Math.sqrt(a))
}

/** Quartier dont le centre est le plus proche de la position. */
export function nearestNeighborhood(lat, lng, neighborhoods) {
  let best = null
  let bestDistance = Infinity
  for (const n of neighborhoods) {
    const distance = haversine(lat, lng, n.center_lat, n.center_lng)
    if (distance < bestDistance) {
      best = n
      bestDistance = distance
    }
  }
  return best
}

export function isInBbox(lat, lng, bbox) {
  return lat >= bbox.min_lat && lat <= bbox.max_lat && lng >= bbox.min_lng && lng <= bbox.max_lng
}
