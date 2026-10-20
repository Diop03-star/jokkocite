// Tous les textes de l'interface sont ici, pour pouvoir ajouter le wolof plus tard.

export const fr = {
  appName: 'JokkoCité',
  tagline: 'Un problème signalé. Le bon service alerté. Une solution suivie.',

  nav: {
    publicMap: 'Carte publique',
    report: 'Signaler un problème',
    myReports: 'Mes signalements',
    login: 'Me connecter',
    register: 'Créer un compte',
    logout: 'Se déconnecter',
    agentSpace: 'Espace agent',
    agentReports: 'Signalements',
    agentMap: 'Carte',
    dashboard: 'Tableau de bord',
  },

  categories: {
    all: 'Tous',
    proprete: 'Propreté',
    eclairage: 'Éclairage',
    voie: 'Voie',
  },

  // Statuts internes (agent, « Mes signalements »)
  status: {
    new: 'Nouveau',
    assigned: 'Affecté',
    in_progress: 'En cours',
    resolved: 'Réglé',
  },

  // Statuts publics (carte) : « Nouveau » et « Affecté » deviennent « En attente »
  publicStatus: {
    pending: 'En attente',
    progress: 'En cours',
    resolved: 'Réglé',
  },

  priority: {
    low: 'Faible',
    medium: 'Moyenne',
    high: 'Élevée',
  },

  api: {
    online: 'API connectée',
    offline: 'API injoignable : lancez le serveur Django',
  },

  comingSoon: 'Écran à construire',
}
