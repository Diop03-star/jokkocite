# JokkoCité — Spécification complète pour Claude Code

> « Un problème signalé. Le bon service alerté. Une solution suivie. »

Projet présenté à la **Cohorte IA de la Mairie de Dakar** (partenariat JOJ), développeur solo.

**Calendrier officiel :**
- **Vendredi 6 novembre** : journée de formation. Il faut **arriver avec un projet déjà en cours** (prototype ou vibecodé) : c'est la condition pour participer.
- **Samedi 7 novembre** : journée de travail pour professionnaliser le projet avec l'IA ; **soumission avant 20 h**.
- **Dimanche 8 novembre** : finale, pitchs devant le jury, cérémonie de clôture.

Objectif : un prototype de bout en bout **fonctionnel pour le 6 novembre**, puis le professionnaliser les 6 et 7. Un flux complet, simple et fiable, avec une démo sans accroc, vaut mieux qu'une application ambitieuse et inachevée. Le jury et les formateurs attendent un usage réel de l'IA et des chiffres solides pour le pitch.

---

## 1. Concept

JokkoCité relie les habitants, les agents de terrain et les responsables municipaux par un processus unique : **signaler → orienter → traiter → suivre**.

**Problème** : les anomalies de l'espace public sont signalées par des canaux dispersés (appels, WhatsApp, réseaux sociaux, échanges directs). Résultat : demandes perdues, pas de responsable identifié, pas de retour au citoyen, pas de pilotage pour la mairie.

**Différence avec un groupe WhatsApp** : un message se perd, un *dossier* a un responsable, un statut, une date, une preuve de résolution et des indicateurs.

**Périmètre à tester d'abord avec une commune partenaire.** Les catégories sont un périmètre de prototype : la commune valide quel service est responsable de quel type de signalement.

### Les 3 catégories du MVP
1. **Propreté et assainissement** : dépôts sauvages, poubelles débordantes, caniveaux obstrués.
2. **Éclairage et équipements publics** : lampadaire endommagé, poteau instable, équipement détérioré.
3. **Stationnement gênant et occupation de la voie publique** : trottoir bloqué, obstacle pour les piétons.

### Rôles
| Rôle | Droits |
|---|---|
| **Citoyen** (compte requis) | Signaler (photo obligatoire), confirmer un signalement existant (« Je confirme »), suivre ses signalements, voir la carte publique, confirmer ou contester la résolution |
| **Agent municipal** | Consulter/filtrer les signalements, carte agent, vérifier, affecter, changer le statut, commenter, joindre une photo de preuve |
| **Administrateur communal** | Catégories, services responsables, comptes agents, tableau de bord. **Pour le MVP : un compte admin + données initiales (seed), sans écran de gestion complet** |

---

## 2. Décisions de conception (à respecter)

Ces décisions remplacent la version initiale du concept :

1. **Compte citoyen obligatoire** (remplace l'idée initiale « signalement sans compte + code de suivi »). Création en ~20 secondes : prénom/nom, téléphone, mot de passe, vérification SMS. Avantages : suivi simple, notifications, limitation du spam, un compte = une confirmation par signalement. Il n'y a **plus de code de suivi**.
2. **Photo obligatoire** pour chaque signalement. Réduit les faux signalements et aide l'agent. Compression côté client avant envoi (connexion faible). Pour l'éclairage, une photo de jour du lampadaire/poteau suffit.
3. **Localisation** = GPS + **repère textuel facultatif** (« en face de la boutique ») car les adresses normalisées sont rares.
4. **Priorité par règles lisibles**, pas par modèle opaque.
5. **Le service responsable vient d'une table de correspondance configurée**, pas de l'IA.
6. **L'IA se limite à une suggestion de catégorie** (appel LLM sur la description), toujours modifiable par l'agent, avec repli par mots-clés si l'API échoue.
7. **Preuve de résolution** : un dossier ne peut passer à « Réglé » sans photo de preuve de l'agent.
8. **Contestation** : le citoyen peut répondre « Toujours là », ce qui rouvre le dossier.

---

## 3. Fonctionnalités par priorité

### P0 — Flux de base (indispensable)
- Inscription / connexion / vérification du téléphone
- Création d'un signalement (catégorie, description, GPS, repère, **photo obligatoire**)
- « Mes signalements » avec statut et progression
- Interface agent : liste, filtres, détail, affectation, statut, commentaire, photo de preuve
- Historique des événements d'un dossier

### P1 — Ce qui rend le projet marquant
- **Carte publique** des signalements (couleurs/symboles par statut, filtres, fiche, « Je confirme »)
- **Avant / Après** : photo du citoyen à côté de la photo de preuve de l'agent
- **« Je confirme »** : au lieu de créer un doublon, le citoyen soutient un signalement existant ; le compteur monte et la priorité augmente
- Suggestion de doublon à la création (signalements proches, même catégorie)
- **Carte agent** avec zones de regroupement et affectation par zone
- **Tableau de bord** : reçus, taux réglés, délai moyen, retards, par catégorie, délai par quartier, urgences

### P2 — Si le temps le permet
- Suggestion de catégorie par LLM
- Notifications (in-app suffit ; SMS optionnel)
- Délai par quartier détaillé

### Hors périmètre (à citer dans le pitch « vision », ne pas coder)
Signalement vocal en wolof, mode hors ligne complet, entrée WhatsApp, écran d'administration complet, badges/points, chatbot, extension à d'autres catégories (eau, voirie), partenaires privés.

---

## 4. Parcours de bout en bout

1. **Citoyen** : crée un compte (une fois) → choisit la catégorie → décrit → position GPS + repère → **ajoute une photo (obligatoire)** → envoie. Si un signalement proche de même catégorie existe, on lui propose de le confirmer.
2. **Système** : valide les champs et la cohérence des coordonnées, calcule la priorité, propose une catégorie (P2), oriente vers le service via la table de correspondance, regroupe par proximité.
3. **Agent** : voit le dossier (priorité, confirmations), vérifie, affecte, passe « En cours », commente, puis « Réglé » **avec photo de preuve**.
4. **Citoyen** : suit l'avancement, voit l'avant/après, répond « Confirmer : c'est réglé » ou « Toujours là » (réouverture).
5. **Responsable** : suit urgences, retards et tendances sur le tableau de bord.

---

## 5. Règles métier

**Statuts** : `new` (Nouveau/Reçu) → `assigned` (Affecté) → `in_progress` (En cours) → `resolved` (Réglé). Une contestation citoyenne (« Toujours là ») repasse le dossier en `in_progress` avec un événement `reopened`.

**Score de priorité** (lisible, configurable) :
```
score = base_catégorie (1 à 3)
      + palier_confirmations (0 si <3 ; 1 si 3-9 ; 2 si ≥10)
      + 1 si le dossier a plus de 3 jours sans résolution
priorité : score ≤2 → faible ; 3-4 → moyenne ; ≥5 → élevée
```
Valeurs de base suggérées : propreté 1, voie publique 1, éclairage/équipement 2 (3 si description contient « instable », « tombé », « fils », « danger »).

**Retard** : `due_at = created_at + SLA` (SLA par catégorie, 72 h par défaut). Un dossier non réglé après `due_at` est « en retard » (visible côté agent/dashboard, pas côté carte publique).

**Regroupement par zone** : signalements de même catégorie, non réglés, à ≤ 100 m les uns des autres (distance haversine), calculé à la volée côté Django.

**Anti-spam / intégrité** :
- compte avec téléphone vérifié obligatoire pour signaler
- limite : 5 signalements/heure/utilisateur (DRF throttling)
- un utilisateur = une confirmation par signalement (contrainte d'unicité)
- coordonnées cohérentes avec la zone de la commune
- photo obligatoire et de type image, taille limitée après compression

**Confidentialité** : la carte publique n'expose **aucune donnée personnelle** (ni nom, ni téléphone). Le téléphone n'est visible que de l'équipe municipale autorisée.

---

## 6. Stack technique

- **Backend** : Python, Django + Django REST Framework, PostgreSQL, JWT (`djangorestframework-simplejwt`), `django-cors-headers`, `django-filter`
- **Frontend** : React (Vite) en **PWA** responsive : mobile pour citoyen, bureau pour agent/admin ; React Router, rôles protégés
- **Carte** : Leaflet / react-leaflet + tuiles OpenStreetMap (gratuit, sans clé)
- **Photos** : compression côté client (`browser-image-compression`) ; stockage Cloudinary ou disque/S3 selon l'hébergement
- **SMS** : mode démo (`DEMO_MODE=true` : code fixe `123456`) ; fournisseur réel optionnel
- **IA** : appel LLM pour la suggestion de catégorie, derrière une fonction isolée avec repli par mots-clés
- **Déploiement** : Render ou Railway (backend + Postgres), Vercel/Netlify ou même hébergeur pour le front, **dès la première semaine**
- Langue de l'interface : français (prévoir des chaînes centralisées pour un ajout ultérieur du wolof)

---

## 7. Modèle de données (proposé)

- **User** : id, full_name, phone (unique), password, role (`citizen`/`agent`/`admin`), commune (FK, null pour citoyen possible), phone_verified (bool), created_at
- **Commune** : id, name
- **Service** : id, commune, name (ex. propreté, éclairage, voirie)
- **Category** : id, key, label, default_service (FK Service), base_priority (1-3), sla_hours
- **Report** : id, reporter (FK User), category (FK), description, latitude, longitude, landmark (texte, nullable), **photo (obligatoire)**, status, priority_score, priority, assigned_service (FK), assigned_agent (FK User, null), suggested_category (FK, null), confirmations_count, created_at, updated_at, due_at, resolved_at (null)
- **Confirmation** : id, report (FK), user (FK), created_at — **unique (report, user)**
- **ReportEvent** (historique) : id, report (FK), actor (FK User), type (`created`/`assigned`/`status_changed`/`comment`/`proof_added`/`reopened`/`citizen_confirmed_resolved`), from_status, to_status, comment, photo (preuve, nullable), created_at

Règle : passage à `resolved` refusé s'il n'existe pas d'événement avec photo de preuve.

---

## 8. API (proposée, préfixe `/api`)

**Auth**
- `POST /auth/register` (full_name, phone, password) → envoie le code SMS
- `POST /auth/verify-phone` (phone, code)
- `POST /auth/login`, `POST /auth/refresh`
- `GET /me`

**Citoyen**
- `POST /reports` (multipart, photo obligatoire) → crée, calcule priorité, service, SLA
- `GET /reports/mine` (filtre par statut)
- `GET /reports/{id}` (détail + historique + photos avant/après)
- `GET /reports/nearby?lat&lng&category` (suggestion anti-doublon, rayon ~100 m)
- `POST /reports/{id}/confirm` et `DELETE /reports/{id}/confirm`
- `POST /reports/{id}/feedback` (`{"resolved": true|false}` → « Confirmer » / « Toujours là »)

**Public**
- `GET /public/reports` (GeoJSON ou liste : id, catégorie, statut, lat/lng, titre, date, confirmations ; **sans données personnelles**) avec filtres catégorie/statut

**Agent**
- `GET /agent/reports` (filtres : statut, catégorie, service, période, en retard ; tri par priorité)
- `GET /agent/reports/{id}`
- `PATCH /agent/reports/{id}` (affectation, statut, catégorie corrigée)
- `POST /agent/reports/{id}/events` (commentaire et/ou photo de preuve)
- `GET /agent/zones` (clusters de la carte agent)
- `POST /agent/zones/assign` (affecter plusieurs dossiers à un service)

**Pilotage**
- `GET /dashboard/stats` (reçus, taux réglés, délai moyen, nb en retard, par catégorie, délai par quartier, urgences)

Permissions DRF par rôle ; les endpoints agent/dashboard sont refusés aux citoyens.

---

## 9. Écrans (maquettes)

Maquettes interactives (privées) : https://claude.ai/artifact/5TPwLr5XgqYcqRbssru6Cu
Si Claude Code ne peut pas ouvrir le lien : exporter les 8 artboards en images dans `docs/maquettes/` et les lui fournir, la description ci-dessous suffit à reconstruire chaque écran.

**Identité visuelle**
- Police : Plus Jakarta Sans (500, 700, 800)
- Fond `#F4F6F5` ; texte `#12211B` ; texte secondaire `#4A5A52` ; vert marque `#0B6B4F` ; vert foncé (barre latérale) `#0B3D2E` ; fond de carte `#DCE6DF`
- Statuts (la couleur n'est jamais seule : symbole en plus) : **En attente** `!` rouge `#C93A3A` (badge fond `#FBE4E4`, texte `#8F1F1F`) ; **En cours** `…` orange `#E08A00` (badge `#FCEBCB` / `#7A4A00`) ; **Réglé** `✓` vert `#1F8A4C` (badge `#DDF1E4` / `#14633A`)
- Cartes blanches arrondies (16 px), boutons ≥ 44 px, vrais `<button>`, `<label>` et `<input>`
- Mobile 390×844 ; bureau 1100×640 (barre latérale à gauche)

**Citoyen (mobile)**
1. **Carte publique** (`Main`) : en-tête JokkoCité, filtres (Tous/Propreté/Éclairage/Voie), carte avec pastilles et légende, fiche du signalement sélectionné (catégorie, titre, quartier, date, badge statut, boutons « Je confirme · N » et « Voir le dossier »), bouton principal « Signaler un problème ».
2. **Créer un compte** (`Compte`) : titre, 3 champs (prénom et nom, téléphone, mot de passe), encadré « Un code SMS vérifie votre numéro. Il n'apparaît jamais sur la carte publique. », bouton « Créer mon compte et continuer », lien « J'ai déjà un compte · Me connecter ».
3. **Signaler** (`Signaler`) : en-tête « Annuler » + « Connecté : [Prénom] » ; 1. catégorie (3 boutons) ; 2. description ; 3. position (mini-carte avec GPS + champ « Repère (facultatif) ») ; **bouton « + Ajouter une photo (obligatoire) »** ; bouton « Envoyer le signalement » (désactivé tant que la photo manque).
4. **Mes signalements** (`Suivi`) : « Bonjour, [Prénom] », badge de mise à jour, onglets Tous/En cours/Réglés, cartes de signalements avec badge statut, barre de progression en 4 étapes, confirmations, lien « Voir l'avant / après » pour les réglés, bouton « + Nouveau signalement ».
5. **Avant / Après** (`Avant`) : retour « ← Carte », badge « Réglé », titre et catégorie, deux photos côte à côte (AVANT / APRÈS), frise (Signalé, Affecté au service, Intervention en cours, Réglé avec dates), note de l'agent, boutons « Confirmer : c'est réglé » et « Toujours là ».

**Mairie (bureau)**
6. **Interface agent** (`Agent`) : barre latérale (Signalements, Carte, Tableau de bord) ; tableau (priorité, signalement, confirmations, statut) avec filtres ; panneau de détail (photo du citoyen, encadré « Suggestion automatique » modifiable, affectation, statut, commentaire, « + Photo de preuve », « Enregistrer »).
7. **Carte agent** (`CarteAgent`) : filtres (catégorie, statut, période, service, « En retard seulement ») ; pastilles avec anneau rouge pour les retards ; zone de regroupement en pointillé (« 6 signalements proches ») ; panneau droit (dossiers de la zone avec priorité, suggestion de regrouper, choix du service, bouton « Affecter les N dossiers », « Ouvrir la liste »).
8. **Tableau de bord** (`Dashboard`) : 4 indicateurs (reçus, taux réglés, délai moyen, en retard), barres par catégorie, délai par quartier, urgences à traiter.

Les chiffres et noms de quartier des maquettes sont des exemples.

---

## 10. Données de démonstration (seed)

- 1 commune, 3 services (propreté, éclairage, voirie), 3 catégories configurées avec service par défaut et SLA
- 1 admin, 2 agents, 3 citoyens
- ~25 signalements répartis sur quartiers réels, avec photos, statuts variés, dont 1 zone de 6 signalements proches, 2 dossiers en retard, 3 dossiers réglés avec photo avant/après
- Idéalement quelques signalements réels collectés auprès d'habitants avant la démo

---

## 11. Plan de réalisation (ordre conseillé)

| Période | Travail |
|---|---|
| 19-20 oct | Cadrage, modèles Django, projet React, déploiement initial |
| 21-25 oct | Auth + SMS (mode démo), création de signalement avec photo, mes signalements |
| 26-28 oct | Interface agent : liste, détail, affectation, statuts, preuve, historique |
| 29 oct-1er nov | Carte publique, « Je confirme », avant/après, carte agent + zones |
| 2-3 nov | Tableau de bord, **suggestion IA** (catégorie, résumé, priorité expliquée), seed de démo |
| 4-5 nov | Tests sur téléphone, correctifs, déploiement stable, enquête auprès d'habitants pour les chiffres du pitch |
| **Ven. 6 nov** | Formation : arriver avec le prototype **déjà fonctionnel et déployé** |
| **Sam. 7 nov** | Professionnalisation avec l'IA, vidéo de démo, README, pitch ; **soumission avant 20 h** (viser 17 h) |
| **Dim. 8 nov** | Finale : pitch devant le jury |

**Si le temps manque, couper dans cet ordre** : détail du tableau de bord → filtres de la carte → zones agent. Ne jamais couper : signalement avec photo → agent → preuve → avant/après.

**L'IA est attendue dans cette cohorte.** Garder la suggestion de catégorie, et si possible ajouter un résumé automatique du signalement pour l'agent et l'explication de la priorité, tout en laissant l'agent décider.

---

## 12. Critères de réussite (démo)

Scénario à rendre fluide et répétable :
1. Ouvrir la carte publique (statuts visibles, « Je confirme »).
2. Créer un compte et signaler un problème depuis un téléphone (photo, position) en ~30 secondes.
3. Voir le dossier arriver côté agent avec priorité et suggestion de catégorie.
4. Affecter, passer « En cours », puis « Réglé » avec photo de preuve.
5. Côté citoyen : notification, avant/après, bouton « Confirmer ».
6. Tableau de bord mis à jour.

Chaque étape doit montrer qui gagne du temps : l'habitant, l'agent, le responsable.

---

## 13. Instructions pour Claude Code

- Travailler par phases dans l'ordre de la section 11, avec un commit par fonctionnalité.
- Commencer par un squelette fonctionnel de bout en bout (compte → signalement → agent), puis enrichir.
- Écrire des tests pour les règles métier critiques : calcul de priorité, unicité de la confirmation, refus de « Réglé » sans preuve, permissions par rôle, rate limiting.
- Isoler en fonctions distinctes : calcul de priorité, regroupement par proximité, suggestion de catégorie, envoi SMS (avec mode démo).
- Garder des variables d'environnement pour les secrets (`DEMO_MODE`, clé LLM, stockage photos).
- Fournir un `README` avec installation, variables d'environnement, commandes de seed et scénario de démo.
- Ne pas ajouter de fonctionnalités hors périmètre sans demande explicite.

---

## 14. Hypothèses à confirmer

- Commune ou quartier de test retenu et services responsables validés avec elle
- SLA par catégorie (72 h proposé)
- Fournisseur SMS réel ou mode démo seulement
- Hébergement et stockage des photos choisis

---

## 15. Décisions prises le 20 octobre

- **Hébergement** : backend + Postgres sur Render, front sur Vercel, photos sur **Cloudinary** (le disque Render est effacé à chaque redéploiement).
- **IA** : pas encore de clé LLM. On code d'abord le **repli par mots-clés** derrière la fonction isolée, puis on branche un LLM plus tard (variable d'environnement).
- **Commune** : pas encore choisie. Le seed utilise une commune de Dakar par défaut avec de vrais noms de quartiers ; on pourra la remplacer.
- **Quartier** : nouveau champ `Report.neighborhood`, choisi dans une liste de quartiers de la commune (modèle `Neighborhood` : id, commune, name, centre lat/lng), **pré-rempli d'après le GPS** (quartier le plus proche). Il alimente le « délai par quartier ».
- **Titre** : nouveau champ `Report.title`, généré automatiquement (IA si disponible, sinon « catégorie/mot-clé + repère »). L'agent peut le modifier.
- **Statuts** : 4 statuts internes (`new`, `assigned`, `in_progress`, `resolved`). Carte publique : `new` et `assigned` affichés « En attente ! ». Agent et « Mes signalements » (barre en 4 étapes) voient les 4 statuts.
- **Méthode** : travail phase par phase, avec une explication et un test après chaque phase (développeur débutant).
