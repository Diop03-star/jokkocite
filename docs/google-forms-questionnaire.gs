/**
 * JokkoCité : crée automatiquement le formulaire Google Forms de l'enquête auprès des habitants
 * (voir docs/questionnaire-enquete.md), avec un tableur pour les réponses.
 *
 * Mode d'emploi :
 *   1. Ouvrir https://script.google.com, puis « Nouveau projet ».
 *   2. Tout effacer, coller ce fichier, puis enregistrer (icône disquette).
 *   3. En haut, choisir la fonction « creerFormulaireHabitants », puis cliquer sur « Exécuter ».
 *   4. Autoriser l'accès à votre compte Google (le script crée le formulaire dans VOTRE Google Drive).
 *   5. Ouvrir le « Journal d'exécution » : il affiche le lien à partager et le lien du tableur.
 *
 * Bonus : la fonction « creerFormulaireAgents » crée le petit questionnaire pour les agents de la mairie.
 */

function creerFormulaireHabitants() {
  var form = FormApp.create('Enquête JokkoCité : les problèmes de rue à Dakar');
  form
    .setDescription(
      "Bonjour ! Je prépare un projet pour améliorer le signalement des problèmes dans les rues de Dakar " +
        "(ordures, lampadaires, trottoirs encombrés). Ce questionnaire prend environ 3 minutes et il est anonyme : " +
        "aucun nom ni numéro n'est demandé. Vous pouvez arrêter quand vous voulez."
    )
    .setProgressBar(true)
    .setCollectEmail(false)
    .setAllowResponseEdits(false)
    .setConfirmationMessage(
      "Merci beaucoup ! Pour information : les ordures relèvent de la commune et de la SONAGED, les lampadaires " +
        "de la Ville ou de la commune, et les trottoirs de la mairie et de la préfecture. C'est justement parce que " +
        "c'est compliqué que je travaille sur ce projet."
    );

  // --- Partie A · Le profil ---------------------------------------------------
  form.addSectionHeaderItem().setTitle('Partie A · Vous');
  form.addTextItem().setTitle('A1. Dans quel quartier habitez-vous ?').setRequired(true);
  form
    .addMultipleChoiceItem()
    .setTitle("A2. Votre tranche d'âge")
    .setChoiceValues(['Moins de 25 ans', '25 à 39 ans', '40 à 59 ans', '60 ans et plus'])
    .setRequired(true);
  form
    .addMultipleChoiceItem()
    .setTitle('A3. Avez-vous un téléphone avec internet ?')
    .setChoiceValues(['Oui', 'Non'])
    .setRequired(true);

  // --- Partie B · Les problèmes constatés -------------------------------------
  form.addPageBreakItem().setTitle('Partie B · Les problèmes près de chez vous');
  form
    .addCheckboxItem()
    .setTitle('B1. Ces 6 derniers mois, avez-vous vu un de ces problèmes près de chez vous ?')
    .setHelpText('Plusieurs réponses possibles.')
    .setChoiceValues([
      "Dépôt sauvage d'ordures ou poubelles qui débordent",
      'Caniveau ou canal bouché, eaux usées',
      'Lampadaire éteint ou en panne',
      'Poteau dangereux, fils électriques qui pendent',
      'Trottoir occupé, véhicule gênant ou épave',
      'Aucun de ces problèmes',
    ])
    .setRequired(true);
  form
    .addMultipleChoiceItem()
    .setTitle('B2. Lequel vous gêne le plus au quotidien ?')
    .setChoiceValues([
      "Dépôt sauvage d'ordures ou poubelles qui débordent",
      'Caniveau ou canal bouché, eaux usées',
      'Lampadaire éteint ou en panne',
      'Poteau dangereux, fils électriques qui pendent',
      'Trottoir occupé, véhicule gênant ou épave',
      'Aucun',
    ]);

  // --- Partie C · Le signalement aujourd'hui (avec saut automatique) ----------
  var pageC1 = form.addPageBreakItem().setTitle("Partie C · Le signalement aujourd'hui");
  var c1 = form.addMultipleChoiceItem().setTitle('C1. Avez-vous déjà signalé un de ces problèmes ?').setRequired(true);

  var pageOui = form.addPageBreakItem().setTitle('Votre signalement');
  form
    .addCheckboxItem()
    .setTitle("C2. Comment l'avez-vous signalé ?")
    .setHelpText('Plusieurs réponses possibles.')
    .setChoiceValues([
      'Appel ou visite à la mairie',
      'Délégué de quartier, chef de quartier ou imam',
      'Groupe WhatsApp',
      'Facebook, TikTok, X ou autre réseau social',
      'Application SetalMa de la SONAGED',
    ])
    .showOtherOption(true);
  form
    .addMultipleChoiceItem()
    .setTitle("C3. Après votre signalement, que s'est-il passé ?")
    .setChoiceValues([
      'Le problème a été réglé',
      "J'ai eu une réponse, mais le problème n'a pas été réglé",
      'Aucune réponse, aucun suivi',
      'Je ne sais pas',
    ]);
  form
    .addMultipleChoiceItem()
    .setTitle('C4. Combien de temps le problème est-il resté avant d’être réglé ?')
    .setChoiceValues(["Moins d'une semaine", '1 à 4 semaines', '1 à 3 mois', 'Plus de 3 mois', 'Il est toujours là']);

  var pageNon = form.addPageBreakItem().setTitle('Pourquoi pas de signalement ?');
  form
    .addCheckboxItem()
    .setTitle("C5. Pourquoi ne l'avez-vous pas signalé ?")
    .setHelpText('Plusieurs réponses possibles.')
    .setChoiceValues([
      "Je ne sais pas à qui m'adresser",
      'Ça ne sert à rien, personne ne réagit',
      "Pas le temps, c'est trop compliqué",
      "Quelqu'un d'autre l'a sûrement déjà fait",
    ])
    .showOtherOption(true);

  // --- Partie D · Qui est responsable ? ---------------------------------------
  var pageD = form.addPageBreakItem().setTitle('Partie D · Qui est responsable ?');
  form
    .addGridItem()
    .setTitle('D1. Savez-vous quel service s’occupe de… ?')
    .setRows(['… ramasser les ordures', '… réparer un lampadaire', '… libérer un trottoir occupé'])
    .setColumns(['Oui', 'Non'])
    .setRequired(true);

  // --- Partie E · La solution (présentée en dernier, de façon neutre) ---------
  form
    .addPageBreakItem()
    .setTitle('Partie E · Une idée de solution')
    .setHelpText(
      "Imaginez une application gratuite où vous prenez une photo du problème. Elle est envoyée au bon service " +
        "de la mairie, et vous suivez où en est le traitement jusqu'à la photo « après ». Vous pouvez aussi " +
        "confirmer un problème déjà signalé par un voisin."
    );
  form
    .addMultipleChoiceItem()
    .setTitle('E1. Utiliseriez-vous une telle application ?')
    .setChoiceValues(['Oui, sûrement', 'Peut-être', 'Non'])
    .setRequired(true);
  form.addParagraphTextItem().setTitle('E1 bis. Si non ou peut-être : pourquoi ?');
  form
    .addMultipleChoiceItem()
    .setTitle('E2. Créer un compte avec votre numéro de téléphone (code reçu par SMS) vous dérangerait-il ?')
    .setChoiceValues(['Non, pas du tout', 'Un peu', 'Oui, beaucoup'])
    .setRequired(true);
  form
    .addMultipleChoiceItem()
    .setTitle("E3. Qu'est-ce qui compte le plus pour vous ?")
    .setChoiceValues([
      'Savoir que mon signalement est arrivé au bon service',
      "Suivre l'avancement (reçu, en cours, réglé)",
      'Voir la preuve que c’est réglé (photo « après »)',
      'Que mon nom ne soit jamais affiché publiquement',
    ])
    .setRequired(true);
  form
    .addMultipleChoiceItem()
    .setTitle('E4. Comment préféreriez-vous signaler ?')
    .setChoiceValues([
      'Une application ou un site internet',
      'Un message WhatsApp',
      'Un message vocal en wolof',
      'Un appel téléphonique',
    ])
    .setRequired(true);

  // --- Sauts automatiques -----------------------------------------------------
  // C1 « Oui » → questions C2 à C4 ; « Non » → question C5.
  c1.setChoices([c1.createChoice('Oui', pageOui), c1.createChoice('Non', pageNon)]);
  // Après C2-C4, on saute C5 et on va directement à la partie D.
  pageNon.setGoToPage(pageD);

  // --- Tableur des réponses ----------------------------------------------------
  var tableur = SpreadsheetApp.create('Réponses : enquête JokkoCité (habitants)');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, tableur.getId());

  Logger.log('✅ Formulaire créé.');
  Logger.log('Lien à partager (répondre) : ' + form.getPublishedUrl());
  Logger.log('Lien pour modifier : ' + form.getEditUrl());
  Logger.log('Tableur des réponses : ' + tableur.getUrl());
}

function creerFormulaireAgents() {
  var form = FormApp.create('Enquête JokkoCité : agents de la mairie');
  form
    .setDescription(
      'Quelques questions sur la façon dont les signalements des habitants sont reçus et suivis aujourd’hui. ' +
        'Anonyme, environ 3 minutes. Merci pour votre aide !'
    )
    .setCollectEmail(false);

  form.addTextItem().setTitle('Commune ou service');
  form
    .addCheckboxItem()
    .setTitle('1. Comment recevez-vous les signalements des habitants ?')
    .setChoiceValues(['Téléphone', 'Visite à la mairie', 'WhatsApp', 'Réseaux sociaux', 'Courrier', 'Délégués de quartier'])
    .showOtherOption(true)
    .setRequired(true);
  form
    .addMultipleChoiceItem()
    .setTitle('2. Combien en recevez-vous environ par semaine ?')
    .setChoiceValues(['Moins de 5', '5 à 20', '20 à 50', 'Plus de 50', 'Je ne sais pas'])
    .setRequired(true);
  form
    .addMultipleChoiceItem()
    .setTitle("3. Comment suivez-vous un signalement jusqu'à sa résolution ?")
    .setChoiceValues(['Cahier ou registre papier', 'Tableur (Excel…)', 'Logiciel ou application', "Pas de suivi formel"])
    .showOtherOption(true)
    .setRequired(true);
  form
    .addCheckboxItem()
    .setTitle('4. Quelles sont les plus grandes difficultés ?')
    .setChoiceValues([
      'Savoir où se trouve exactement le problème',
      'Savoir quel service doit intervenir',
      'Avoir les moyens (personnel, matériel)',
      'Prévenir l’habitant quand c’est réglé',
      'Prouver que le travail a été fait',
    ])
    .showOtherOption(true)
    .setRequired(true);
  form
    .addParagraphTextItem()
    .setTitle('5. Selon vous, qui est responsable des ordures, de l’éclairage et des trottoirs dans votre :commune ?');

  var tableur = SpreadsheetApp.create('Réponses : enquête JokkoCité (agents)');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, tableur.getId());

  Logger.log('✅ Formulaire agents créé.');
  Logger.log('Lien à partager : ' + form.getPublishedUrl());
  Logger.log('Tableur des réponses : ' + tableur.getUrl());
}
