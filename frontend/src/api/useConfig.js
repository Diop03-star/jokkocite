import { useEffect, useState } from 'react'
import { api } from './client'

let cache = null

/** Catégories, quartiers et zone de la commune (chargés une seule fois). */
export function useConfig() {
  const [config, setConfig] = useState(cache)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (cache) return
    api
      .config()
      .then((data) => {
        cache = data
        setConfig(data)
      })
      .catch(setError)
  }, [])

  return { config, error }
}
