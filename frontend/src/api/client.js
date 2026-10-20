// Client HTTP de l'API Django.
// En local, VITE_API_URL est vide : Vite redirige /api vers Django (voir vite.config.js).

const API_URL = (import.meta.env.VITE_API_URL || '') + '/api'

export async function apiFetch(path, { method = 'GET', body, token, headers = {} } = {}) {
  const isForm = body instanceof FormData
  const response = await fetch(API_URL + path, {
    method,
    headers: {
      ...(isForm || !body ? {} : { 'Content-Type': 'application/json' }),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...headers,
    },
    body: isForm ? body : body ? JSON.stringify(body) : undefined,
  })

  const data = response.status === 204 ? null : await response.json().catch(() => null)
  if (!response.ok) {
    const error = new Error(data?.detail || `Erreur ${response.status}`)
    error.status = response.status
    error.data = data
    throw error
  }
  return data
}

export const api = {
  health: () => apiFetch('/health'),
}
