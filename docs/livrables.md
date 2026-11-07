# JokkoCité : dossier de soumission

> **Un problème signalé. Le bon service alerté. Une solution suivie.**

AI Cohort · De l'idée au marché · Ville de Dakar · 7 novembre 2026

| | |
|---|---|
| **Démo en ligne** | https://jokkocite.vercel.app |
| **API (santé)** | https://jokkocite-api.onrender.com/api/health |
| **Porteur** | El Hadji Ibrahima Diop, développeur solo |

> Le serveur gratuit s'endort après 15 minutes sans visite. Le premier chargement peut prendre **environ 1 minute**, ensuite l'application est rapide.

---

## 01 · Vision produit et proposition de valeur

**Le problème.** À Dakar, les problèmes de l'espace public (dépôts sauvages, caniveaux bouchés, lampadaires cassés, trottoirs bloqués) sont signalés par des canaux dispersés : appels, WhatsApp, Facebook, bouche-à-oreille. Les demandes se perdent, personne n'en est clairement responsable, l'habitant n'a jamais de réponse et la mairie n'a pas de chiffres pour décider où agir.

**La vision.** Que chaque plainte d'un habitant **arrive au bon service et revienne avec une réponse**. *Jokko* veut dire « relier » en wolof : JokkoCité relie les habitants, les agents de terrain et la mairie dans un seul circuit : **signaler → orienter → traiter → suivre**.

**La proposition de valeur.** Un message WhatsApp se perd. Un **dossier JokkoCité** a un responsable, un statut, une date et une preuve.

| Pour qui | Ce qu'il gagne |
|---|---|
| **L'habitant** | Signaler en 30 secondes avec une photo et le GPS, suivre son dossier, voir l'avant / après et valider lui-même la résolution. Son nom n'est jamais affiché publiquement. |
| **L'agent de terrain** | Des dossiers clairs (photo, position, repère, résumé par l'IA, priorité), sans doublons, regroupés par zone. |
| **La mairie** | Un tableau de bord : signalements reçus, taux de résolution, délais, retards, quartiers qui bloquent. Et la confiance des habitants. |

**L'IA, utile et sous contrôle.** L'IA lit **la photo et la description** pour proposer la catégorie, un titre, un résumé pour l'agent et le risque pour les passants. Elle suggère, l'agent décide. La priorité vient de règles lisibles, le service responsable d'une table configurée par la commune, et si l'IA est indisponible, l'application continue avec un repli par mots-clés. Aucune donnée personnelle n'est envoyée à l'IA.

---

## 02 · Analyse du marché et de la concurrence

**Le marché.** La Ville de Dakar compte **19 communes d'arrondissement**, chacune avec ses services de propreté, d'éclairage et de voirie, et la région de Dakar concentre une grande partie de la population urbaine du Sénégal. Le client est **la collectivité** (Ville ou commune), comme pour tout service municipal ; l'habitant utilise le service gratuitement. Au-delà de Dakar, toutes les villes du Sénégal et de la sous-région ont le même besoin.

**Le besoin, vérifié sur le terrain.** Enquête auprès de **21 habitants** (24 et 25 octobre 2026, résultats provisoires) :

| Constat | Chiffre |
|---|---|
| Ont vu au moins un problème près de chez eux en 6 mois | **19 sur 21** (9 sur 10) |
| N'ont jamais signalé | **15 sur 21** (7 sur 10) |
| … parce qu'ils ne savent pas à qui s'adresser | **10 sur 15** (2 sur 3) |
| Ont signalé, et le problème est toujours là | **4 sur 6** |
| Ne savent pas quel service répare un lampadaire ou libère un trottoir | **14 sur 21** (2 sur 3) |
| Ce qui compte le plus pour eux | L'anonymat, puis le suivi du dossier |

*Limites honnêtes : échantillon jeune (14 sur 21 ont moins de 25 ans) et en partie hors Ville de Dakar (Kounoune, Bambilor). À élargir pendant le pilote.*

**La concurrence.**

| Solution | Forces | Limites |
|---|---|---|
| Groupes WhatsApp, appels, pages Facebook | Gratuits, déjà utilisés par tous | Aucun responsable, aucun statut, aucune preuve, aucun chiffre. Les messages se noient. |
| Numéros verts et accueil de la mairie | Contact officiel | Pas de suivi pour l'habitant, pas de photo ni de position précise, pas de données agrégées. |
| Applications étrangères (FixMyStreet au Royaume-Uni, SeeClickFix aux États-Unis, « Dans ma rue » à Paris) | Prouvent que le besoin est réel et que les villes adoptent ces outils | Pensées pour des villes avec des adresses normalisées et une connexion stable, sans wolof ni mobilisation de quartier. |

**Notre différence : pensé pour Dakar.** Repère textuel quand il n'y a pas d'adresse (« en face de la boutique »), photo compressée pour les connexions faibles, carte publique anonyme, « Je confirme » entre voisins au lieu des doublons, clôture impossible sans photo de preuve, et « Je m'en occupe » inspiré du Set Setal.

---

## 03 · Parcours utilisateur et MVP

**Le parcours de bout en bout**

1. **L'habitant** crée un compte en 20 secondes (téléphone vérifié par SMS), choisit la catégorie, décrit, ajoute **une photo (obligatoire)**, la position GPS et un repère. Si un signalement proche de même catégorie existe déjà, on lui propose de le **confirmer** plutôt que d'en créer un doublon.
2. **Le système** calcule la priorité avec des règles lisibles, oriente vers le bon service, et l'**IA analyse la photo et le texte** (catégorie, titre, résumé, risque).
3. **L'agent** voit le dossier sur sa liste et sa carte par zone, l'affecte, le passe « En cours », commente, puis le passe « Réglé » **avec une photo de preuve** (sinon c'est refusé).
4. **L'habitant** voit l'**avant / après** et répond « C'est réglé » ou « Toujours là », ce qui rouvre le dossier.
5. **Le responsable** suit les urgences, les retards et les délais par quartier sur le tableau de bord.

**Le MVP, en ligne et fonctionnel**

| Fonction | État |
|---|---|
| Compte citoyen avec vérification du téléphone | ✅ |
| Signalement avec photo obligatoire, GPS et repère | ✅ |
| Carte publique anonyme, filtres, « Je confirme » | ✅ |
| Suggestion de doublon à la création | ✅ |
| Analyse IA de la photo et du texte, avec repli par mots-clés | ✅ |
| Interface agent : liste, filtres, affectation, statuts, commentaires, historique | ✅ |
| Carte agent avec zones de regroupement et affectation par zone | ✅ |
| Preuve photo obligatoire pour « Réglé », avant / après, réouverture | ✅ |
| Tableau de bord : taux réglés, délai moyen, retards, délai par quartier | ✅ |
| « Je m'en occupe » : un habitant règle lui-même un petit problème de propreté | ✅ |
| Tests automatiques des règles métier (priorité, preuve, permissions, anti-spam…) | ✅ |

**3 catégories pour le prototype :** propreté et assainissement ; éclairage et équipements publics ; stationnement gênant et occupation du trottoir.

**Technologies :** React (application web mobile) sur Vercel, API Django REST et PostgreSQL sur Render, photos sur Cloudinary, carte OpenStreetMap, IA multimodale pour l'analyse photo et texte.

---

## 04 · Une première amélioration concrète : « Je m'en occupe »

**D'où elle vient.** L'enquête et les échanges avec les habitants ont montré qu'une partie d'entre eux sont prêts à agir eux-mêmes sur un petit problème de propreté, comme lors des journées **Set Setal**, mais que rien ne reconnaît ni ne trace cet effort.

**Ce qui a changé dans le produit.**
- Sur un signalement de **propreté**, un habitant peut cliquer sur **« Je m'en occupe »**.
- Il a **48 heures** pour agir et envoyer **une photo de preuve**. Le dossier passe alors en avant / après comme pour un agent.
- Sa prise en charge **ne bloque jamais la mairie** : si rien n'arrive, elle expire seule au bout de 48 heures. L'auteur du signalement peut toujours rouvrir le dossier.
- C'est **réservé à la propreté** : jamais l'éclairage ni l'électricité, pour la sécurité des habitants.

**Pourquoi c'est important.** La mairie traite moins de petits dossiers, les habitants deviennent acteurs de leur quartier, et chaque action citoyenne devient visible et mesurable.

**Autres améliorations faites pendant la cohorte :** localisation GPS plus fiable (second essai par le réseau, message qui explique la vraie cause d'un échec), zone élargie à toute la région de Dakar avec la distance affichée hors zone, analyse IA de la photo en plus du texte.

---

## 05 · Stratégie de lancement

**Étape 1 · Un pilote de 3 mois dans une commune de Dakar.**
- Choisir avec la Ville une commune volontaire et valider avec elle **quel service traite quel type de problème** (la table d'orientation).
- Former **les agents de terrain** de la commune (une demi-journée) et leur responsable au tableau de bord.
- Mesurer **le délai de traitement avant et après** JokkoCité, le taux de dossiers réglés et la satisfaction des habitants.

**Étape 2 · Faire venir les habitants.**
- **Les relais de quartier** : délégués de quartier, associations, ASC, badienou gox, qui peuvent aussi signaler pour d'autres.
- **Des affiches avec QR code** dans les marchés, écoles, mosquées et arrêts de bus de la commune.
- **Les journées Set Setal** : lancer JokkoCité pendant une journée de nettoyage, avec « Je m'en occupe ».
- **Les radios communautaires et les groupes WhatsApp** existants, qui renvoient vers l'application au lieu de la remplacer.
- **Montrer les résultats** : publier chaque mois les avant / après et le nombre de dossiers réglés. La preuve donne envie de signaler.

**Modèle économique.** La collectivité paie un abonnement annuel (hébergement, stockage des photos, SMS, maintenance), comme pour un service municipal. L'habitant ne paie jamais. Le prototype tourne aujourd'hui sur des offres gratuites.

**Indicateurs de réussite du pilote :** nombre de signalements, part réglée, délai moyen, part de dossiers clôturés avec preuve, nombre de confirmations entre voisins.

---

## 06 · Pitch et démonstration

**Le pitch en une minute.** À Dakar, 9 habitants sur 10 voient des problèmes dans leur quartier, mais 7 sur 10 ne les signalent jamais, le plus souvent parce qu'ils ne savent pas à qui s'adresser. Et quand ils signalent, le problème reste souvent là. JokkoCité transforme chaque signalement en un dossier suivi : une photo, une position, un responsable, un statut, et une preuve de résolution. L'IA lit la photo et le texte pour aider l'agent, sans jamais décider à sa place. L'habitant voit l'avant / après et valide lui-même. Et la mairie voit enfin où ça bloque, quartier par quartier.

**La démonstration (2 min 30).**
1. **Carte publique** : un dépôt sauvage au marché Tilène, « Je confirme · 14 » : 14 voisins au lieu de 14 doublons.
2. **Signaler** depuis le téléphone : photo, GPS, repère, en 30 secondes.
3. **Côté agent** : l'analyse IA (résumé, risque), l'affectation, le passage « En cours ».
4. **« Réglé » refusé sans preuve**, puis accepté avec la photo de preuve.
5. **Avant / après** côté habitant, qui confirme que c'est réglé.
6. **Tableau de bord** : taux de résolution, retards, délai par quartier.

**Pour tester vous-même :** ouvrez https://jokkocite.vercel.app. La carte publique est visible sans compte. Pour signaler, créez un compte avec un numéro de téléphone : en mode démo, le code SMS est toujours **123456**.

*Les signalements affichés sont des données de démonstration, pas de vrais dossiers de la mairie.*

---

## 07 · Feuille de route

| Quand | Étape |
|---|---|
| **Novembre 2026** | Finale de la cohorte. Rencontre avec les services de la Ville pour choisir la commune pilote et valider la table d'orientation. |
| **Décembre 2026** | Adaptation à la commune pilote : ses quartiers, ses services, ses comptes agents. SMS réels. Formation des agents. |
| **Janvier à mars 2027** | **Pilote de 3 mois** : lancement pendant une journée Set Setal, affiches QR code, relais de quartier. Mesure des délais avant et après. |
| **Avril à juin 2027** | **Signalement vocal en wolof** et **entrée par WhatsApp**, pour les habitants qui n'utilisent pas d'application. Notifications à l'habitant à chaque étape. |
| **Second semestre 2027** | Extension à d'autres communes de Dakar, nouvelles catégories (eau, voirie), écran d'administration pour que chaque commune gère ses services. Mise en conformité complète avec la CDP (protection des données personnelles). |
| **2028** | Données ouvertes pour la Ville (tendances par quartier) et ouverture à d'autres villes du Sénégal. |

**Ce dont nous avons besoin :** une commune partenaire pour le pilote, un contact dans les services techniques de la Ville, et un financement pour 3 mois d'hébergement, de SMS et de formation.

---

## 08 · Démo, prototype et site web

- **Application en ligne :** https://jokkocite.vercel.app
- **API :** https://jokkocite-api.onrender.com/api/health
- **Fonctionne sur téléphone et sur ordinateur**, sans installation.
- Le premier chargement peut prendre environ 1 minute (serveur gratuit en veille).
