# JokkoCité : scénario de démo

> « Un problème signalé. Le bon service alerté. Une solution suivie. »

**Durée de la démo : 4 min** (dans un pitch d'environ 7 min). Une version courte de 2 min 30 s est donnée à la fin.
**Matériel :** un **téléphone** (le citoyen) et un **ordinateur projeté** (la mairie).
**Règle d'or :** à chaque étape, dire **qui gagne du temps** : l'habitant, l'agent ou le responsable.

---

## 1. Préparation

### La veille
- [ ] **Réinitialiser la démo** : ouvrir `https://jokkocite-api.onrender.com/admin` et se connecter avec le compte administrateur (`770000001` et le mot de passe `DEMO_PASSWORD`). Aller dans **Signalements**, cocher n'importe quel signalement, choisir l'action **« Réinitialiser toute la démo »** et cliquer sur **Envoyer**.
- [ ] **Supprimer les signalements de répétition** créés avec ton numéro, depuis la même page : les cocher, choisir **« Supprimer »**. Les 25 signalements de démo sont recréés par la réinitialisation, pas les tiens.
- [ ] Sur l'ordinateur, poser sur le bureau une photo **`apres.jpg`** : la photo de preuve « après intervention » (un trottoir propre, par exemple).
- [ ] Avoir **un numéro de téléphone jamais utilisé** sur le site pour créer le compte en direct. Un numéro ne peut avoir qu'un compte.
- [ ] Répéter le scénario **deux fois de bout en bout**, chronomètre en main, puis réinitialiser.
- [ ] Enregistrer la **vidéo de secours** (voir la section 4).

### 15 minutes avant de passer
- [ ] **Réveiller le serveur** : ouvrir `https://jokkocite-api.onrender.com/api/health`. Le serveur gratuit s'endort après 15 min sans visite et met environ 1 min à se réveiller. La réponse doit contenir `"ia": "clé configurée"`.
- [ ] **Ordinateur** :
  - ouvrir https://jokkocite.vercel.app et se connecter comme **agent** (`770000002`) ;
  - ouvrir **trois onglets** : *Signalements*, *Carte*, *Tableau de bord* ;
  - zoom du navigateur à 110 % pour la salle.
- [ ] **Téléphone** :
  - **se déconnecter** et ouvrir https://jokkocite.vercel.app sur la carte publique ;
  - activer la **localisation** et autoriser le navigateur à l'utiliser ;
  - batterie chargée, mode avion désactivé, connexion 4G de secours.
- [ ] Tester l'IA une fois : ouvrir un dossier côté agent et cliquer sur **« Réanalyser avec l'IA »**. Le badge **« ✦ Analyse IA »** doit apparaître.

---

## 2. Le déroulé (4 min)

### Étape 1 · La carte publique (30 s), sur le téléphone projeté ou montré
**Montrer :** les pastilles **!** (en attente), **…** (en cours) et **✓** (réglé), puis le filtre **Propreté**.
**Toucher** la pastille « Dépôt sauvage · entrée du marché Tilène », puis montrer **« Je confirme · 14 »**.

> « Aujourd'hui, un dépôt sauvage est signalé dix fois sur WhatsApp et le message se perd. Ici, chaque habitant voit ce qui est déjà signalé. Au lieu de créer un doublon, il **confirme** : 14 voisins ont confirmé, et la priorité monte toute seule. Aucun nom ni téléphone n'apparaît sur la carte. »

*Qui gagne : l'habitant, qui sait que c'est déjà signalé, et l'agent, qui n'a pas de doublons à trier.*

### Étape 2 · Créer un compte et signaler (60 s), sur le téléphone
1. Toucher **« Signaler un problème »**, puis **« Créer un compte »** : prénom et nom, ton numéro neuf, un mot de passe.
2. Saisir le code SMS **123456** (mode démo).
3. Choisir **Propreté**. Description : *« Des sacs d'ordures éventrés bloquent le trottoir devant l'école »*.
4. Montrer la **position GPS** sur la mini-carte, et le quartier rempli automatiquement.
5. **Prendre la photo** avec l'appareil photo, puis **Envoyer**.

> « Vingt secondes pour créer un compte, trente pour signaler. Le compte et la photo obligatoire limitent les faux signalements. La photo est compressée sur le téléphone : ça passe même avec une connexion faible. »

*Qui gagne : l'habitant, qui n'a ni coup de fil à passer ni bon interlocuteur à chercher.*

### Étape 3 · Le dossier arrive à la mairie, analysé par l'IA (45 s), sur l'ordinateur
1. Onglet *Signalements* : taper **« école »** dans la recherche pour retrouver le dossier.
2. Montrer l'encadré **« ✦ Analyse IA »** : le résumé pour l'agent, le **risque** pour les passants, la catégorie confirmée.
3. Montrer la **priorité expliquée** (« Catégorie : +1… ») et le **service proposé** automatiquement.

> « L'IA de Gemini a regardé **la photo et le texte**. Elle résume le problème pour l'agent et signale le risque. Mais elle ne fait que **suggérer** : l'agent garde la décision, et la priorité vient de règles lisibles, pas d'une boîte noire. Si l'IA est indisponible, l'application continue avec des mots-clés. »

*Qui gagne : l'agent, qui n'a pas besoin de rappeler l'habitant pour comprendre.*

> **Si le badge affiche « Mots-clés »** : cliquer sur **« Réanalyser avec l'IA »** en direct. C'est une bonne occasion de montrer que l'IA est réelle.

### Étape 4 · Affecter, traiter, prouver (45 s), sur l'ordinateur
1. **Affecter à** : *Service propreté*. **Statut** : *En cours*. Note publique : *« Équipe passée ce matin »*. Cliquer sur **Enregistrer**.
2. Choisir **Réglé** : le bouton se grise avec le message **« ajoutez une photo de preuve »**.

> « Impossible de clôturer sans preuve : fini les dossiers fermés sur le papier. »

3. Cliquer sur **« + Photo de preuve »**, choisir `apres.jpg`, puis **Enregistrer**.

*Qui gagne : le responsable, car chaque dossier a un responsable, une date et une preuve.*

### Étape 5 · Le citoyen voit l'avant / après (30 s), sur le téléphone
1. Ouvrir **« Mes signalements »** : le badge **« 1 nouvelle mise à jour »** apparaît.
2. Toucher **« Voir l'avant / après »** : les deux photos côte à côte, la frise datée et la note de l'agent.
3. Toucher **« Confirmer : c'est réglé »**.

> « L'habitant voit le résultat, et c'est lui qui valide. S'il répond **« Toujours là »**, le dossier se rouvre automatiquement. »

*Qui gagne : l'habitant, qui reçoit un retour et peut faire confiance à sa mairie.*

### Étape 6 · Le pilotage (30 s), sur l'ordinateur
1. Onglet *Carte* : montrer la **zone en pointillé « 6 signalements proches »** au marché Tilène, puis le bouton **« Affecter les 6 dossiers »** en un clic, et l'**anneau rouge** autour des dossiers en retard.
2. Onglet *Tableau de bord* : reçus, taux réglés, délai moyen, **en retard**, délai par quartier, urgences.

> « Le responsable voit où ça bloque : quels quartiers attendent trop, quelles urgences traiter. Six signalements au même endroit deviennent **une seule intervention**. »

*Qui gagne : le responsable, qui pilote avec des chiffres au lieu de rumeurs.*

---

## 3. Phrases de conclusion (30 s)

> « Un message WhatsApp se perd. Un **dossier JokkoCité** a un responsable, un statut, une date, une preuve et des indicateurs. »

**Vision** (sans la montrer) : signalement vocal en wolof, mode hors ligne, entrée par WhatsApp, autres catégories (eau, voirie). Grâce au format standard de l'IA, la mairie pourra aussi **héberger son propre modèle** pour garder les données des habitants chez elle.

**Les chiffres du pitch** : tirés de l'enquête auprès des habitants, **provisoires (21 réponses au 25 octobre)**. Ne jamais présenter les données de démo comme réelles.
- « 9 habitants sur 10 ont vu un problème près de chez eux, mais 7 sur 10 ne l'ont jamais signalé, le plus souvent parce qu'ils ne savent pas à qui s'adresser. »
- « Quand ils signalent, 4 fois sur 6 le problème est toujours là. »

---

## 4. Plans de secours

| Problème | Que faire |
|---|---|
| Le serveur met longtemps à répondre | Il dort : ouvrir `/api/health` et attendre 1 min. Pour l'éviter, le réveiller 15 min avant. |
| L'IA affiche « Mots-clés » | Cliquer sur « Réanalyser avec l'IA ». Si ça persiste : « l'IA est saturée, l'application continue avec les mots-clés : la démo ne casse jamais ». |
| Le GPS ne trouve pas la position | Choisir le quartier dans la liste et déplacer la pastille à la main : c'est prévu dans l'application. |
| Le numéro de téléphone est « déjà utilisé » | Utiliser un autre numéro, ou se connecter avec la citoyenne de démo `770000011`. |
| Pas d'internet dans la salle | Passer la **vidéo de secours** : enregistrer à l'avance tout ce scénario, écrans du téléphone et de l'ordinateur. |
| Pas assez de temps | Prendre la version courte ci-dessous. |

## 5. Version courte (2 min 30 s)
1. **Carte publique** et « Je confirme · 14 » (20 s).
2. **Signaler** avec un compte déjà connecté (citoyenne de démo `770000011`) : photo, puis envoi (40 s).
3. **Côté agent** : l'analyse IA, puis « Réglé » refusé sans preuve, puis la preuve ajoutée (50 s).
4. **Avant / après** sur le téléphone (20 s).
5. **Tableau de bord** (20 s).
