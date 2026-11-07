// Client HTTP de l'API Django.
// En local, VITE_API_URL est vide : Vite redirige /api vers Django (voir vite.config.js).

// Le « / » final éventuel est retiré : « https://x.onrender.com/ » donnerait « //api » (erreur 404).
const API_URL = (import.meta.env.VITE_API_URL || '').replace(/\/+$/, '') + '/api'
const STORAGE_KEY = 'jokkocite.session'

// --- Session (jetons + profil), gardée dans le navigateur -----------------

let session = readSession()
const listeners = new Set()

function readSession() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || null
  } catch {
    return null
  }
}

export function getSession() {
  return session
}

export function setSession(value) {
  session = value
  try {
    if (value) localStorage.setItem(STORAGE_KEY, JSON.stringify(value))
    else localStorage.removeItem(STORAGE_KEY)
  } catch {
    /* stockage indisponible : la session reste en mémoire */
  }
  listeners.forEach((listener) => listener(session))
}

export function onSessionChange(listener) {
  listeners.add(listener)
  return () => listeners.delete(listener)
}

// --- Requêtes ---------------------------------------------------------------

async function rawFetch(path, { method = 'GET', body, access } = {}) {
  const isForm = body instanceof FormData
  const response = await fetch(API_URL + path, {
    method,
    headers: {
      ...(isForm || !body ? {} : { 'Content-Type': 'application/json' }),
      ...(access ? { Authorization: `Bearer ${access}` } : {}),
    },
    body: isForm ? body : body ? JSON.stringify(body) : undefined,
  })
  const data = response.status === 204 ? null : await response.json().catch(() => null)
  return { response, data }
}

async function refreshAccess() {
  if (!session?.refresh) return false
  const { response, data } = await rawFetch('/auth/refresh', { method: 'POST', body: { refresh: session.refresh } })
  if (!response.ok) return false
  setSession({ ...session, access: data.access })
  return true
}

export async function apiFetch(path, options = {}) {
  let { response, data } = await rawFetch(path, { ...options, access: session?.access })

  // Jeton expiré : on le renouvelle une fois, puis on réessaie.
  if (response.status === 401 && session?.refresh) {
    if (await refreshAccess()) {
      ;({ response, data } = await rawFetch(path, { ...options, access: session.access }))
    } else {
      setSession(null)
    }
  }

  if (!response.ok) {
    const error = new Error(errorMessage(data, response.status))
    error.status = response.status
    error.data = data
    throw error
  }
  return data
}

/** Transforme une erreur Django REST Framework en phrase lisible. */
function errorMessage(data, status) {
  if (status === 429) return 'Trop de tentatives. Réessayez un peu plus tard.'
  if (!data) return status >= 500 ? 'Le serveur rencontre un problème. Réessayez.' : `Erreur ${status}`
  if (typeof data.detail === 'string') return data.detail
  const first = Object.values(data).flat()[0]
  return typeof first === 'string' ? first : `Erreur ${status}`
}

/** Erreurs par champ, pour les afficher sous chaque champ du formulaire. */
export function fieldErrors(error) {
  const result = {}
  if (error?.data && typeof error.data === 'object') {
    for (const [field, messages] of Object.entries(error.data)) {
      result[field] = Array.isArray(messages) ? messages[0] : String(messages)
    }
  }
  return result
}

/** { status: 'new', q: '' } → « ?status=new » (les valeurs vides sont ignorées) */
function toQuery(filters) {
  const query = new URLSearchParams(Object.entries(filters).filter(([, value]) => value)).toString()
  return query ? `?${query}` : ''
}

export const api = {
  health: () => apiFetch('/health'),
  config: () => apiFetch('/config'),

  register: (body) => apiFetch('/auth/register', { method: 'POST', body }),
  verifyPhone: (body) => apiFetch('/auth/verify-phone', { method: 'POST', body }),
  resendCode: (phone) => apiFetch('/auth/resend-code', { method: 'POST', body: { phone } }),
  login: (body) => apiFetch('/auth/login', { method: 'POST', body }),
  me: () => apiFetch('/me'),

  phoneStart: (phone, fullName) => apiFetch('/auth/phone', { method: 'POST', body: { phone, full_name: fullName } }),

  createReport: (formData) => apiFetch('/reports', { method: 'POST', body: formData }),
  suggestReport: (formData) => apiFetch('/reports/suggest', { method: 'POST', body: formData }),
  followReport: (id, token) => apiFetch(`/reports/${id}/follow`, { method: 'POST', body: { token } }),
  myReports: () => apiFetch('/reports/mine'),
  report: (id) => apiFetch(`/reports/${id}`),
  nearby: ({ lat, lng, category }) =>
    apiFetch(`/reports/nearby?${new URLSearchParams({ lat, lng, category })}`),
  confirm: (id) => apiFetch(`/reports/${id}/confirm`, { method: 'POST' }),
  unconfirm: (id) => apiFetch(`/reports/${id}/confirm`, { method: 'DELETE' }),
  feedback: (id, resolved) => apiFetch(`/reports/${id}/feedback`, { method: 'POST', body: { resolved } }),
  claim: (id) => apiFetch(`/reports/${id}/claim`, { method: 'POST' }),
  releaseClaim: (id) => apiFetch(`/reports/${id}/claim`, { method: 'DELETE' }),
  citizenResolve: (id, formData) => apiFetch(`/reports/${id}/resolve`, { method: 'POST', body: formData }),

  // Carte publique (sans compte)
  publicReports: (filters = {}) => apiFetch(`/public/reports${toQuery(filters)}`),
  publicReport: (id) => apiFetch(`/public/reports/${id}`),

  // Espace mairie
  agentOptions: () => apiFetch('/agent/options'),
  agentReports: (filters = {}) => apiFetch(`/agent/reports${toQuery(filters)}`),
  agentZones: (filters = {}) => apiFetch(`/agent/zones${toQuery(filters)}`),
  agentAssignZone: (reportIds, serviceId) =>
    apiFetch('/agent/zones/assign', {
      method: 'POST',
      body: { report_ids: reportIds, assigned_service: Number(serviceId) },
    }),
  agentReport: (id) => apiFetch(`/agent/reports/${id}`),
  dashboard: (period) => apiFetch(`/dashboard/stats?period=${period}`),
  agentAnalyze: (id) => apiFetch(`/agent/reports/${id}/analyze`, { method: 'POST' }),
  agentUpdate: (id, formData) => apiFetch(`/agent/reports/${id}`, { method: 'PATCH', body: formData }),
}
