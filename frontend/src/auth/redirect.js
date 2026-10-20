/**
 * Page où envoyer un utilisateur après connexion.
 * `from` (la page demandée avant la connexion) n'est suivie que si elle correspond
 * à son espace : un agent va toujours vers /mairie, un citoyen jamais.
 */
export function homeFor(user, from) {
  const municipal = user.role !== 'citizen'
  if (from && from.startsWith('/mairie') === municipal) return from
  return municipal ? '/mairie' : '/mes-signalements'
}
