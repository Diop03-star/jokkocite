import { useEffect, useState } from 'react'
import { api } from '../api/client'
import { fr } from '../i18n/fr'

/** Petit indicateur de connexion à l'API (utile pendant le développement). */
export default function ApiStatus() {
  const [online, setOnline] = useState(null)

  useEffect(() => {
    api
      .health()
      .then(() => setOnline(true))
      .catch(() => setOnline(false))
  }, [])

  if (online === null) return null
  return (
    <p className="muted" style={{ fontSize: '0.8rem', margin: 0 }} role="status">
      <span aria-hidden="true">{online ? '●' : '○'}</span> {online ? fr.api.online : fr.api.offline}
    </p>
  )
}
