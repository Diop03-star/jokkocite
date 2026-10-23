# JokkoCité

> Un problème signalé. Le bon service alerté. Une solution suivie.

Plateforme de signalement des anomalies de l'espace public : **signaler → orienter → traiter → suivre**.
Spécification complète : [JokkoCite_SPEC.md](JokkoCite_SPEC.md) · Maquettes : [docs/maquettes](docs/maquettes).

| Dossier | Contenu |
|---|---|
| `backend/` | API Django + Django REST Framework |
| `frontend/` | Application React (Vite), mobile pour le citoyen, bureau pour la mairie |
| `docs/` | Maquettes des 8 écrans |

## Prérequis

- Python 3.12 ou plus récent
- Node.js 20 ou plus récent

## Installation (une seule fois)

### Backend

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate        # Windows (Git Bash : source .venv/Scripts/activate)
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed
```

### Frontend

```bash
cd frontend
npm install
```

## Lancer en local

Deux terminaux :

```bash
cd backend && .venv/Scripts/python manage.py runserver
```

```bash
cd frontend && npm run dev
```

- Application : http://localhost:5173 (en bas de la carte, « API connectée » confirme le lien avec Django)
- Administration Django : http://127.0.0.1:8000/admin
- Santé de l'API : http://127.0.0.1:8000/api/health

## Comptes de démonstration (créés par `seed`)

Mot de passe commun : la valeur de `DEMO_PASSWORD` dans `.env` (`jokko2026` par défaut). **Démo uniquement.**

| Rôle | Téléphone | Nom |
|---|---|---|
| Administrateur | 770000001 | Admin Mairie |
| Agent (propreté) | 770000002 | Moussa Ndiaye |
| Agent (éclairage) | 770000003 | Fatou Sarr |
| Citoyens | 770000011 à 770000013 | Awa Diop, Ibrahima Fall, Mariama Ba |

En local, l'écran « Me connecter » propose des boutons qui remplissent un compte de démo (absents de la version déployée).

En mode démo (`DEMO_MODE=true`), aucun SMS n'est envoyé : le code de vérification est toujours **123456**.

## Tests

```bash
cd backend && .venv/Scripts/python manage.py test
```

Les tests couvrent les règles métier critiques : calcul de priorité, unicité de la confirmation, refus de « Réglé » sans photo de preuve, réouverture, échéance, distances GPS, inscription et code SMS, permissions par rôle, photo obligatoire, zone de la commune, limite de 5 signalements par heure, affectation, tri par priorité, filtres agent, carte publique sans donnée personnelle, « Je confirme », anti-doublon, avis du citoyen, zones.

## API (préfixe `/api`)

| Méthode | Adresse | Rôle |
|---|---|---|
| GET | `/health` | L'API répond-elle ? |
| GET | `/config` | Catégories, quartiers, zone de la commune (public) |
| POST | `/auth/register` | Inscription (nom, téléphone, mot de passe) → envoie le code SMS |
| POST | `/auth/verify-phone` | Vérifie le code → renvoie les jetons JWT |
| POST | `/auth/resend-code` | Renvoie un code |
| POST | `/auth/login`, `/auth/refresh` | Connexion, renouvellement du jeton |
| GET | `/me` | Profil connecté |
| POST | `/reports` | Nouveau signalement (multipart, photo obligatoire, 5/heure max) |
| GET | `/reports/mine?status=…` | Mes signalements |
| GET | `/reports/{id}` | Dossier + historique (auteur ou mairie) |
| GET | `/reports/nearby?lat&lng&category` | Signalements proches non réglés (anti-doublon, 100 m) |
| POST / DELETE | `/reports/{id}/confirm` | « Je confirme » / retirer sa confirmation |
| POST | `/reports/{id}/feedback` | `{"resolved": true}` « c'est réglé » ou `false` « Toujours là » (réouverture) |
| GET | `/public/reports?category&status` | Carte publique, sans donnée personnelle (`status` = pending, progress, resolved) |
| GET | `/public/reports/{id}` | Dossier public (Avant / Après) |
| GET | `/agent/zones` | Zones de regroupement (même catégorie, non réglés, ≤ 100 m) |
| POST | `/agent/zones/assign` | Affecter plusieurs dossiers à un service |
| GET | `/agent/options` | Services, agents, catégories, statuts (mairie) |
| GET | `/agent/reports` | Liste triée par priorité ; filtres `status`, `category`, `service`, `period` (jours), `overdue`, `q` |
| GET | `/agent/reports/{id}` | Détail complet : téléphone du citoyen, raisons de la priorité, historique |
| PATCH | `/agent/reports/{id}` | Catégorie, affectation, statut, commentaire, `proof_photo` — tout ou rien |
| POST | `/agent/reports/{id}/events` | Commentaire et/ou photo de preuve |

## Variables d'environnement (backend)

Voir [backend/.env.example](backend/.env.example) : `DEBUG`, `SECRET_KEY`, `DATABASE_URL` (vide = SQLite), `DEMO_MODE` (code SMS fixe `123456`), `DEMO_PASSWORD`, zone GPS de la commune.

| Variable | Rôle |
|---|---|
| `CLOUDINARY_URL` | Stockage des photos (`cloudinary://API_KEY:API_SECRET@CLOUD_NAME`) |
| `LLM_API_KEY` | Clé de l'IA (Google AI Studio). Absente : suggestions par mots-clés |
| `LLM_BASE_URL` | Facultatif. Fournisseur « compatible OpenAI » (défaut : Gemini). Ex. Groq, NVIDIA NIM, modèle hébergé |
| `LLM_MODELS` | Facultatif. Modèles essayés dans l'ordre (défaut : `gemini-flash-lite-latest,gemini-flash-latest`) |
| `LLM_TIMEOUT`, `LLM_TOTAL_BUDGET` | Facultatif. Délai par modèle (8 s) et délai total (14 s) avant repli sur les mots-clés |

## Scénario de démo

Le déroulé minute par minute du pitch, la préparation et les plans de secours sont dans [docs/scenario-demo.md](docs/scenario-demo.md).
Le questionnaire de l'enquête auprès des habitants (chiffres du pitch) est dans [docs/questionnaire-enquete.md](docs/questionnaire-enquete.md).

**Réinitialiser la démo en ligne** (après une répétition) : `/admin` avec le compte administrateur, puis **Signalements**, cocher n'importe quel signalement et lancer l'action **« Réinitialiser toute la démo »**. Les signalements créés à la main ne sont pas touchés, et les photos déjà envoyées sont réutilisées.

## Données de démonstration

```bash
cd backend && .venv/Scripts/python manage.py seed_demo --reset
```

25 signalements dans de vrais quartiers : une zone de 6 signalements proches (marché Tilène, Médina), 2 dossiers en retard, 8 dossiers réglés avec avant / après. Les photos sont des **illustrations marquées « Illustration de démo »** : déposez de vraies photos dans `backend/demo_photos/proprete/`, `eclairage/`, `voie/` (et `apres/`) pour les remplacer. En ligne, la démo est créée automatiquement au premier démarrage.

## IA

L'IA (Gemini Flash, gratuit) analyse **la photo et la description** : catégorie suggérée, titre, résumé pour l'agent, point d'attention sur le risque. Elle **suggère seulement** : l'agent garde la décision et la priorité reste calculée par des règles lisibles. Si l'IA est saturée ou absente, l'application bascule sur les mots-clés (la démo ne casse jamais). Aucune donnée personnelle n'est envoyée.

## Organisation du code

- `backend/communes/` : commune, quartiers, services, catégories (table de correspondance catégorie → service)
- `backend/accounts/` : utilisateurs (citoyen, agent, admin) identifiés par téléphone
- `backend/reports/` : signalements, confirmations, historique
  - `services/priority.py` : calcul de priorité lisible et expliqué
  - `services/geo.py` : distances, zone de la commune, quartier le plus proche
  - `services/ai.py` : analyse IA (catégorie, titre, résumé, risque) avec repli automatique
  - `services/suggest.py` : repli par mots-clés (catégorie et titre)
  - `dashboard.py` : indicateurs du tableau de bord
  - `services/zones.py` : regroupement par zone (≤ 100 m, de proche en proche)
- `backend/accounts/sms.py` : envoi et vérification des codes SMS (mode démo)
- `frontend/src/i18n/fr.js` : tous les textes de l'interface (prêt pour le wolof)
- `frontend/src/styles/theme.css` : identité visuelle

## Avancement

- [x] **Phase 1** : modèles, règles de priorité testées, seed, squelette React (thème, navigation, rôles)
- [x] **Phase 2** : inscription + SMS démo, connexion JWT, création de signalement (photo compressée, GPS ou quartier, repère), mes signalements, dossier avec historique
- [x] **Phase 3** : interface agent (liste triée par priorité, filtres, détail, suggestion expliquée, affectation, statut, commentaire, photo de preuve, historique) + avant / après côté citoyen
- [x] **Phase 4** : carte publique OpenStreetMap, « Je confirme », suggestion anti-doublon, mini-carte avec pastille déplaçable, Avant / Après avec « c'est réglé » / « Toujours là », carte agent avec zones et affectation groupée
- [x] **Phase 5** : IA (Gemini, photo + texte, repli mots-clés, bouton « Réanalyser »), tableau de bord, données de démonstration
- [x] Déploiement Render + Vercel + Cloudinary (photos), vérifié en ligne le 21 oct.
