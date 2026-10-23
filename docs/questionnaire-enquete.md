# Enquête auprès des habitants : questionnaire JokkoCité

**Objectif :** obtenir des chiffres fiables pour le pitch, et vérifier que les choix de JokkoCité (compte obligatoire, photo, suivi) conviennent aux habitants.
**Durée :** environ 3 minutes par personne. **Anonyme.** Peut être posé à l'oral, en français ou en wolof.
**Cible :** au moins **50 personnes** (idéalement 100), dans **3 ou 4 quartiers différents**, de tous âges, hommes et femmes, pas seulement des proches.

---

## Avant de commencer (à lire à la personne)

> « Bonjour, je suis étudiant et je prépare un projet pour améliorer le signalement des problèmes dans les rues de Dakar : ordures, lampadaires, trottoirs encombrés. Est-ce que vous accepteriez de répondre à quelques questions, environ 3 minutes ? C'est anonyme : je ne note ni votre nom ni votre numéro. Vous pouvez arrêter quand vous voulez. »

☐ La personne accepte (sinon, ne pas poursuivre).

---

## Partie A · Le profil (3 questions)

**A1. Dans quel quartier habitez-vous ?** ____________________

**A2. Votre tranche d'âge**
☐ Moins de 25 ans ☐ 25 à 39 ans ☐ 40 à 59 ans ☐ 60 ans et plus

**A3. Avez-vous un téléphone avec internet ?**
☐ Oui ☐ Non

---

## Partie B · Les problèmes constatés (2 questions)

**B1. Ces 6 derniers mois, avez-vous vu un de ces problèmes près de chez vous ?** *(plusieurs réponses possibles)*
☐ Dépôt sauvage d'ordures ou poubelles qui débordent
☐ Caniveau ou canal bouché, eaux usées
☐ Lampadaire éteint ou en panne
☐ Poteau dangereux, fils électriques qui pendent
☐ Trottoir occupé, véhicule gênant ou épave
☐ Aucun de ces problèmes *(passer à la partie D)*

**B2. Lequel vous gêne le plus au quotidien ?** *(une seule réponse, parmi celles cochées en B1)*
____________________

---

## Partie C · Le signalement aujourd'hui (5 questions)

**C1. Avez-vous déjà signalé un de ces problèmes ?**
☐ Oui ☐ Non *(passer à C5)*

**C2. Comment l'avez-vous signalé ?** *(plusieurs réponses possibles)*
☐ Appel ou visite à la mairie
☐ Délégué de quartier, chef de quartier ou imam
☐ Groupe WhatsApp
☐ Facebook, TikTok, X ou autre réseau social
☐ Application SetalMa de la SONAGED
☐ Autre : ____________________

**C3. Après votre signalement, que s'est-il passé ?**
☐ Le problème a été réglé
☐ J'ai eu une réponse, mais le problème n'a pas été réglé
☐ Aucune réponse, aucun suivi
☐ Je ne sais pas

**C4. Combien de temps le problème est-il resté avant d'être réglé ?**
☐ Moins d'une semaine ☐ 1 à 4 semaines ☐ 1 à 3 mois ☐ Plus de 3 mois ☐ Il est toujours là

**C5. *(Seulement si NON en C1)* Pourquoi ne l'avez-vous pas signalé ?** *(plusieurs réponses possibles)*
☐ Je ne sais pas à qui m'adresser
☐ Ça ne sert à rien, personne ne réagit
☐ Pas le temps, c'est trop compliqué
☐ Quelqu'un d'autre l'a sûrement déjà fait
☐ Autre : ____________________

---

## Partie D · Qui est responsable ? (1 question)

**D1. Savez-vous quel service s'occupe de… ?** *(pour chaque ligne : Oui / Non)*

| | Oui | Non |
|---|---|---|
| … ramasser les ordures | ☐ | ☐ |
| … réparer un lampadaire | ☐ | ☐ |
| … libérer un trottoir occupé | ☐ | ☐ |

*(Ne pas donner la réponse avant la fin du questionnaire.)*

---

## Partie E · La solution (4 questions, à poser en dernier)

*Lire d'abord cette description, de façon neutre :*
> « Imaginez une application gratuite où vous prenez une photo du problème. Elle est envoyée au bon service de la mairie, et vous suivez où en est le traitement jusqu'à la photo "après". Vous pouvez aussi confirmer un problème déjà signalé par un voisin. »

**E1. Utiliseriez-vous une telle application ?**
☐ Oui, sûrement ☐ Peut-être ☐ Non *(pourquoi ? ______________)*

**E2. Créer un compte avec votre numéro de téléphone (code reçu par SMS) vous dérangerait-il ?**
☐ Non, pas du tout ☐ Un peu ☐ Oui, beaucoup

**E3. Qu'est-ce qui compte le plus pour vous ?** *(une seule réponse)*
☐ Savoir que mon signalement est arrivé au bon service
☐ Suivre l'avancement (reçu, en cours, réglé)
☐ Voir la preuve que c'est réglé (photo « après »)
☐ Que mon nom ne soit jamais affiché publiquement

**E4. Comment préféreriez-vous signaler ?** *(une seule réponse)*
☐ Une application ou un site internet
☐ Un message WhatsApp
☐ Un message vocal en wolof
☐ Un appel téléphonique

---

## Fin (à lire à la personne)
> « Merci beaucoup ! Pour information : les ordures relèvent de la commune et de la SONAGED, les lampadaires de la Ville ou de la commune, et les trottoirs de la mairie et de la préfecture. C'est justement parce que c'est compliqué que je travaille sur ce projet. »

*Facultatif, sur une feuille séparée pour que les réponses restent anonymes :* « Voulez-vous tester l'application ? Si oui, laissez un prénom et un numéro. »

---

## Comment l'utiliser

### Avant
- **Créer le formulaire Google Forms automatiquement** avec le script [google-forms-questionnaire.gs](google-forms-questionnaire.gs) :
  1. ouvrir https://script.google.com, puis « Nouveau projet » ;
  2. tout effacer, coller le contenu du script, puis enregistrer ;
  3. choisir la fonction `creerFormulaireHabitants`, cliquer sur **Exécuter** et autoriser l'accès ;
  4. ouvrir le **journal d'exécution** : il donne le lien à partager et le lien du tableur des réponses.

  Le saut automatique est déjà réglé : si la personne n'a jamais signalé (C1 = Non), elle passe directement à C5. La fonction `creerFormulaireAgents` crée le questionnaire des agents.
- Pour enquêter **sans connexion** sur le terrain, **KoboToolbox** est une alternative gratuite très utilisée au Sénégal.
- **Tester le questionnaire** sur 3 personnes et reformuler ce qui n'est pas compris, surtout en wolof.

### Pendant
- Varier les lieux : marché, arrêt de bus, sortie de mosquée, université, boutiques.
- Poser les questions **sans orienter les réponses**, et ne présenter JokkoCité **qu'à la partie E**.
- Noter le **nombre de refus** : c'est utile pour être honnête sur l'échantillon.

### Après : des chiffres prêts pour le pitch
| Question | Phrase du pitch |
|---|---|
| B1 | « **__ %** des habitants interrogés ont vu un dépôt sauvage près de chez eux ces 6 derniers mois. » |
| C1 et C5 | « Seuls **__ %** ont déjà signalé un problème. Les autres, le plus souvent parce qu'ils **ne savent pas à qui s'adresser** (__ %). » |
| C3 | « Parmi ceux qui ont signalé, **__ %** n'ont reçu **aucune réponse**. » |
| C4 | « Pour __ % d'entre eux, le problème est resté **plus d'un mois**. » |
| D1 | « **__ %** ne savent pas quel service ramasse les ordures. » |
| E1 et E2 | « **__ %** utiliseraient l'application, et __ % acceptent de créer un compte avec leur numéro. » |
| E4 | Justifie (ou non) la vision : vocal en wolof, WhatsApp. |
| A3 | « __ % ont un téléphone avec internet » : à comparer avec E4 pour parler d'inclusion. |

**Règles d'honnêteté pour le jury :**
- Toujours donner la **taille de l'échantillon** (« sur 64 habitants de 4 quartiers, interrogés du 25 au 31 octobre ») : ce n'est pas un sondage représentatif.
- Calculer les pourcentages **sur les personnes concernées** : C3 se calcule seulement sur ceux qui ont signalé.
- Ne jamais arrondir à la hausse, et garder le fichier des réponses en cas de question.

---

## Bonus : 5 questions pour les agents de la mairie (journée du 6 novembre)

1. Comment recevez-vous aujourd'hui les signalements des habitants (téléphone, visite, WhatsApp, réseaux sociaux…) ?
2. Combien en recevez-vous environ par semaine ?
3. Comment suivez-vous un signalement jusqu'à sa résolution (cahier, tableur, rien) ?
4. Quelle est la plus grande difficulté : savoir où c'est, savoir qui doit intervenir, avoir les moyens, prévenir l'habitant ?
5. Qui est responsable, selon vous, des ordures, de l'éclairage et des trottoirs dans votre commune ?

Leurs réponses valident le **tableau de correspondance des services** de JokkoCité et donnent au jury le point de vue de la mairie, en plus de celui des habitants.
