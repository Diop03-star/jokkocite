# JokkoCité : la vidéo de démo

**Une seule vidéo, deux usages :**
- **la soumission du 7 novembre** (avant 20 h, viser 17 h) ;
- **la vidéo de secours du 8 novembre**, si internet ou le serveur lâche pendant le pitch.

**Durée visée : 2 min 45 au maximum.** Format MP4, 1080p.

**Méthode conseillée :** enregistrer les écrans **sans parler**, puis ajouter la **voix off** au montage. C'est plus simple : tu peux recommencer une phrase sans refaire toute la démo.

---

## 1. Les outils (gratuits, déjà sur ton matériel)

| Besoin | Outil | Comment |
|---|---|---|
| Filmer l'écran du PC | **Outil Capture d'écran** de Windows 11 | `Windows + Maj + R`, sélectionner la fenêtre du navigateur, cliquer sur « Démarrer » |
| Filmer l'écran du téléphone | Enregistreur d'écran intégré | **Android** : volet des réglages rapides → « Enregistrement d'écran ». **iPhone** : Centre de contrôle → bouton d'enregistrement |
| Monter la vidéo et enregistrer la voix | **Clipchamp** (installé avec Windows 11) | Menu Démarrer → « Clipchamp » |
| Transférer les vidéos du téléphone | Câble USB, ou Google Drive / WhatsApp Web (s'envoyer à soi-même en qualité « document ») | |

Si l'Outil Capture d'écran ne propose pas la vidéo, utiliser la **Xbox Game Bar** : `Windows + Alt + R` démarre et arrête l'enregistrement de la fenêtre active.

---

## 2. La préparation (15 min)

- [ ] **Réinitialiser la démo** depuis l'administration (voir [scenario-demo.md](scenario-demo.md), section 1).
- [ ] **Réveiller le serveur** : ouvrir https://jokkocite-api.onrender.com/api/health et attendre la réponse, avec `"ia": "clé configurée"`.
- [ ] **Mode « Ne pas déranger »** sur le PC **et** sur le téléphone : aucune notification ne doit apparaître dans la vidéo.
- [ ] **PC** : navigateur en plein écran (`F11`), barre de favoris masquée, zoom à 110 %, se connecter comme **agent** (`770000002`).
- [ ] **Téléphone** : batterie chargée, luminosité au maximum, se déconnecter, localisation activée.
- [ ] Préparer `apres.jpg` (la photo de preuve) sur le bureau du PC.
- [ ] **Attention, la vidéo sera vue par d'autres** : le numéro que tu tapes à l'écran sera lisible. Utilise un numéro que tu acceptes de montrer, ou floute-le au montage.

---

## 3. Le découpage (storyboard)

Chaque plan est un fichier vidéo séparé. Filme chaque plan **deux fois** et garde le meilleur. Ne t'inquiète pas des temps morts : tu les couperas au montage.

| # | Temps | Écran | Ce qu'on filme | Voix off |
|---|---|---|---|---|
| 1 | 0:00 – 0:08 | Titre (Clipchamp) | « JokkoCité » + le slogan sur fond vert `#0B3D2E` | *(musique douce, pas de voix)* |
| 2 | 0:08 – 0:25 | Photo + vidéo | Photo d'un dépôt sauvage (léger zoom, 8 s), puis la vidéo du lampadaire couché (9 s) | A |
| 3 | 0:25 – 0:40 | Téléphone | Carte publique → filtre Propreté → pastille du marché Tilène → « Je confirme · 14 » | B |
| 4 | 0:40 – 1:10 | Téléphone | Créer un compte (code `123456`) → Propreté → description → GPS et quartier → photo → Envoyer | C |
| 5 | 1:10 – 1:35 | PC | Recherche « école » → encadré « ✦ Analyse IA » → priorité expliquée → service proposé | D |
| 6 | 1:35 – 2:00 | PC | Affecter, « En cours » → « Réglé » refusé sans preuve → « + Photo de preuve » → Enregistrer | E |
| 7 | 2:00 – 2:20 | Téléphone | « Mes signalements » → « 1 nouvelle mise à jour » → avant / après → « Confirmer : c'est réglé » | F |
| 8 | 2:20 – 2:35 | PC | Carte agent : zone « 6 signalements proches » → tableau de bord | G |
| 9 | 2:35 – 2:45 | Titre (Clipchamp) | Slogan + `jokkocite.vercel.app` + ton nom | H |

**Astuce plan 4 :** la création de compte est longue à l'écran. Au montage, **accélère-la ×2** et garde la vitesse normale pour la photo et l'envoi.

**Astuce plan 7 :** sur l'avant / après, laisse **3 secondes** sans voix. C'est l'image la plus forte de la vidéo.

---

## 4. Le texte de la voix off

Lis lentement, en souriant. Environ 2 mots par seconde.

**A (problème)**
> « À Dakar, un dépôt sauvage ou un poteau électrique tombé peut être signalé dix fois sur WhatsApp, au téléphone ou sur Facebook, et rester là des semaines. Pas parce que personne ne veut agir, mais parce que personne ne sait qui doit agir. »

**B (carte publique)**
> « Avec JokkoCité, chaque habitant voit ce qui est déjà signalé. Au lieu de créer un doublon, il confirme : quatorze voisins ont confirmé, et la priorité monte toute seule. »

**C (signaler)**
> « Signaler prend trente secondes : la catégorie, une description, la position GPS et une photo obligatoire. La photo est compressée sur le téléphone, pour passer même avec une connexion faible. »

**D (analyse IA)**
> « À la mairie, l'agent reçoit le dossier déjà analysé par l'IA. Elle a lu la photo et le texte : elle résume le problème et signale le risque pour les passants. Mais elle ne fait que suggérer : l'agent décide, et la priorité vient de règles lisibles. »

**E (preuve)**
> « L'agent affecte le dossier au bon service. Et impossible de le clôturer sans photo de preuve : fini les dossiers fermés sur le papier. »

**F (avant / après)**
> « L'habitant reçoit la mise à jour et voit le résultat. *(3 secondes de silence)* C'est lui qui confirme. S'il répond “Toujours là”, le dossier se rouvre. »

**G (pilotage)**
> « Le responsable voit où ça bloque : les quartiers en retard, les urgences, et six signalements au même endroit regroupés en une seule intervention. »

**H (conclusion)**
> « JokkoCité. Un problème signalé. Le bon service alerté. Une solution suivie. »

---

## 5. Le montage dans Clipchamp

1. **Créer une vidéo** → format **16:9**.
2. **Importer** tous tes plans (glisser les fichiers dans « Vos médias »).
3. Les poser **dans l'ordre** sur la ligne de temps, puis **couper** les débuts, fins et temps morts (ciseaux, ou touche `S`).
4. **Vidéos du téléphone** (verticales) : les placer au centre, sur un fond vert `#0B3D2E` (onglet « Arrière-plans »), pour remplir l'écran 16:9.
5. **Titres** : onglet « Texte » pour les plans 1 et 9, et un petit sous-titre en haut de chaque plan (« L'habitant signale », « L'agent traite »…).
6. **Voix off** : onglet « Enregistrer et créer » → « Audio ». Enregistre chaque bloc (A à H) séparément, dans une pièce calme, le téléphone ou le micro près de la bouche. Cale chaque bloc sur son plan.
7. **Musique** (facultatif) : une musique libre de droits de la bibliothèque Clipchamp, volume à **10-15 %** sous la voix.
8. **Floute** le numéro de téléphone si besoin (onglet « Filtres » ou un rectangle de couleur par-dessus).
9. **Exporter** en **1080p**.

---

## 6. Avant de rendre la vidéo

- [ ] La regarder **en entier**, avec le son, sur le PC **et** sur le téléphone.
- [ ] La faire regarder à **quelqu'un qui ne connaît pas le projet** : a-t-il compris le problème et la solution ?
- [ ] Durée ≤ 2 min 45. Aucune notification, aucun mot de passe, aucune donnée personnelle visible.
- [ ] Garder **trois copies** pour le 8 novembre : sur le PC (**hors ligne**, pas seulement dans le cloud), sur le téléphone, sur une clé USB.
- [ ] Pour la soumission : vérifier le format demandé par les organisateurs (fichier ou lien). Si c'est un lien, YouTube en mode **« Non répertoriée »** convient bien.
- [ ] **Réinitialiser la démo** après le tournage, pour retrouver les 25 signalements propres.
