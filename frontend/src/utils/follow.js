// Signalement envoyé sans compte, en attente d'être rattaché à un numéro (« Suivre mon dossier »).
// Gardé le temps de l'onglet : si l'habitant revient de la saisie du code, on le retrouve.

const KEY = 'jokkocite.follow'

export function saveFollow(id, token) {
  try {
    sessionStorage.setItem(KEY, JSON.stringify({ id, token }))
  } catch {
    /* stockage indisponible : on passe aussi le jeton dans la navigation */
  }
}

export function readFollow() {
  try {
    return JSON.parse(sessionStorage.getItem(KEY)) || null
  } catch {
    return null
  }
}

export function clearFollow() {
  try {
    sessionStorage.removeItem(KEY)
  } catch {
    /* rien à faire */
  }
}
