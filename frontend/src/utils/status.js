// Statut interne → statut public (« Nouveau » et « Affecté » = « En attente »)
export function toPublicStatus(status) {
  if (status === 'resolved') return 'resolved'
  if (status === 'in_progress') return 'progress'
  return 'pending'
}
