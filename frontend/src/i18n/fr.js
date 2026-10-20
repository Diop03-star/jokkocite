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

  // Statuts internes (agent)
  status: {
    new: 'Nouveau',
    assigned: 'Affecté',
    in_progress: 'En cours',
    resolved: 'Réglé',
  },

  // Statuts vus par le citoyen dans « Mes signalements »
  citizenStatus: {
    new: 'Reçu',
    assigned: 'Affecté',
    in_progress: 'En cours',
    resolved: '✓ Réglé',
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

  auth: {
    registerTitle: 'Créer mon compte',
    registerIntro: 'Une seule fois, en 20 secondes. Vous pourrez suivre tous vos signalements.',
    fullName: 'Prénom et nom',
    fullNamePlaceholder: 'Ex. Awa Diop',
    phone: 'Téléphone',
    phonePlaceholder: '77 000 00 00',
    password: 'Mot de passe',
    passwordPlaceholder: '6 caractères minimum',
    smsInfo: "Un code SMS vérifie votre numéro. Il n'apparaît jamais sur la carte publique.",
    registerSubmit: 'Créer mon compte et continuer',
    haveAccount: "J'ai déjà un compte · Me connecter",
    loginTitle: 'Me connecter',
    loginIntro: 'Avec le numéro et le mot de passe de votre compte.',
    loginSubmit: 'Me connecter',
    noAccount: 'Pas encore de compte ? Créer un compte',
    verifyTitle: 'Vérifier mon numéro',
    verifyIntro: (phone) => `Entrez le code à 6 chiffres envoyé par SMS au ${phone}.`,
    code: 'Code SMS',
    demoHint: 'Mode démo : le code est 123456.',
    verifySubmit: 'Vérifier et continuer',
    resend: 'Renvoyer le code',
    resent: 'Nouveau code envoyé.',
    devAccounts: 'Comptes de démo (local uniquement)',
    loading: 'Un instant…',
  },

  newReport: {
    cancel: '← Annuler',
    connectedAs: (name) => `Connecté : ${name}`,
    title: 'Signaler un problème',
    step1: '1. Catégorie',
    step2: '2. Description',
    descriptionPlaceholder: 'Que voyez-vous ?',
    step3: '3. Position',
    locating: 'Recherche de votre position…',
    located: (accuracy) => `Position GPS détectée (± ${accuracy} m)`,
    locationFallback: 'GPS indisponible : la position du quartier sera utilisée.',
    locationOutside: 'Vous semblez hors de la commune : la position du quartier sera utilisée.',
    retryLocation: 'Réessayer le GPS',
    neighborhood: 'Quartier',
    neighborhoodPlaceholder: 'Choisir le quartier',
    landmark: 'Repère (facultatif)',
    landmarkPlaceholder: 'Ex : en face de la boutique',
    addPhoto: '+ Ajouter une photo (obligatoire)',
    changePhoto: 'Changer la photo',
    compressing: 'Préparation de la photo…',
    photoReady: (size) => `Photo prête (${size} Ko)`,
    submit: 'Envoyer le signalement',
    sending: 'Envoi en cours…',
    missing: 'Il manque : ',
    missingItems: {
      category: 'la catégorie',
      description: 'la description',
      position: 'la position ou le quartier',
      photo: 'la photo',
    },
    success: (service) => `Signalement envoyé au ${service.toLowerCase()}. Vous serez informé de son avancement.`,
  },

  myReports: {
    hello: 'Bonjour',
    updates: (n) => (n > 1 ? `${n} nouvelles mises à jour` : '1 nouvelle mise à jour'),
    tabs: { all: 'Tous', open: 'En cours', resolved: 'Réglés' },
    empty: "Vous n'avez encore rien signalé.",
    emptyTab: 'Aucun signalement dans cet onglet.',
    team: (service) => `Équipe ${service} affectée`,
    confirmations: (n) => (n > 1 ? `${n} confirmations` : `${n} confirmation`),
    beforeAfter: "Voir l'avant / après →",
    details: 'Voir le dossier →',
    newReport: '+ Nouveau signalement',
    retry: 'Réessayer',
  },

  api: {
    online: 'API connectée',
    offline: 'API injoignable : lancez le serveur Django',
  },

  comingSoon: 'Écran à construire',
}
