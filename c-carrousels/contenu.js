// Textes des carrousels. Les textes reprennent ceux publiés le 20/12 (dossier Drive
// « Carrousels FORGE dégradé - prêts Insta »), seul le visuel change.
// Règles de la marque : pas de prix ni de promesse de revenu, jamais « formation » pour FORGE,
// pas de tiret cadratin à l'écran.

const CARROUSELS = {

  // 29/12 : Combien pour se lancer
  combien: {
    marches: ['Dépôt-vente', 'Petit stock', 'Enseigne', 'Grand parc'],
    slides: [
      {
        type: 'couverture',
        photo: 'assets/img/etiquette.jpg',
        photoStyle: 'background-size:auto 1500px;background-position:-30px -400px;',
        voile: 'background:linear-gradient(180deg, rgba(10,10,10,0) 0%, rgba(10,10,10,0) 48%, rgba(10,10,10,.9) 64%, #0A0A0A 80%)',
        surPhoto: '<div class="sur-etiquette">?</div>',
        auteur: "16 ans dans l'achat-revente auto",
        top: 850,
        taille: 92,
        titre: 'Combien il faut <em>vraiment</em> pour se lancer ?',
        sous: 'Ceux qui disent « le capital ne compte pas » te mentent. Ceux qui disent « il faut être riche » aussi.',
      },
      {
        type: 'mythes',
        kick: 'Ce que tu entends',
        titre: 'Une question qui revient souvent.',
        phrases: ['Le capital ne compte pas.', 'Il faut être riche pour commencer.'],
        topCorps: 790,
        corps: ['<strong>La réalité est plus nuancée.</strong> Tout dépend du modèle choisi, et de ce que tu veux construire.'],
      },
      {
        type: 'modele', num: 1, kick: 'Modèle 1 sur 4',
        titre: 'Le dépôt-vente en solo.',
        corps: ["Statut d'auto-entrepreneur, peu de charges, pas de locaux.", "Tu vends la voiture des autres, tu n'immobilises rien.", 'Ton budget part dans la structure : assurance pro, outils, communication.'],
        main: "C'est comme ça que j'ai commencé.", topMain: 800,
        jauge: ['Capital immobilisé', 0, 'Aucune voiture à toi'],
      },
      {
        type: 'modele', num: 2, kick: 'Modèle 2 sur 4',
        titre: 'Le petit stock.',
        topCorps: 400,
        lignes: [['ACHETER', 'Quelques voitures pour constituer ton stock.'], ['PRÉVOIR', 'Remise en état, stockage et frais fixes.'], ['GARDER', 'Une trésorerie pour les imprévus.']],
        main: 'Tu immobilises du capital.', topMain: 805,
        jauge: ['Capital immobilisé', 3, 'Tes voitures, ta trésorerie'],
      },
      {
        type: 'modele', num: 3, kick: 'Modèle 3 sur 4',
        titre: "L'enseigne.",
        corps: ['Une franchise avec une marque, des outils, un accompagnement.', "Le même budget qu'un stock en solo, mais tu valorises plus vite et tu évites beaucoup d'erreurs."],
        main: "Tu n'achètes pas que des voitures. Tu achètes un système.", topMain: 780,
        jauge: ['Capital immobilisé', 3, "Comme un petit stock"],
      },
      {
        type: 'modele', num: 4, kick: 'Modèle 4 sur 4',
        photo: 'assets/img/parc.jpg',
        photoStyle: 'background-size:auto 1350px;background-position:62% 0;opacity:.32;filter:grayscale(.4);',
        voile: 'background:linear-gradient(180deg, rgba(10,10,10,.6), rgba(10,10,10,.2) 40%, rgba(10,10,10,.85) 75%)',
        titre: 'Le grand parc.',
        corps: ["Du volume, des locaux, une équipe. C'est une entreprise complète, pas un lancement.", "On y arrive, on n'y démarre pas."],
        main: "Le sommet de l'échelle. Pas la première marche.", topMain: 775,
        jauge: ['Capital immobilisé', 4, 'Une entreprise complète'],
      },
      {
        type: 'coussin', kick: 'Quel que soit le modèle',
        titre: 'La ligne que tout le monde oublie : <em>le coussin.</em>',
        barre: ['Ton lancement', 'Réserve'],
        etiquette: 'le coussin', flecheX: 520,
        corps: ['Garde <strong>une partie de ton budget en réserve.</strong>', 'Pas pour acheter. Pour encaisser le premier pépin sans couler.'],
        main: "Ta première erreur coûtera de l'argent. Prévois-la.", topMain: 1060,
      },
      {
        type: 'liste', kick: 'Ce qui compte vraiment',
        titre: 'Ce qui ne dépend pas du budget.',
        items: ['Savoir estimer une voiture.', 'Savoir chiffrer une remise en état.', 'Connaître le cadre juridique.', 'Savoir vendre.'],
        topListe: 410, topCorps: 880,
        corps: ['Le capital finance ton activité. <strong>Les compétences la protègent.</strong>'],
        main: "L'argent sans la méthode, c'est juste des erreurs plus grosses.", topMain: 1030,
      },
      {
        type: 'citation', kick: 'La phrase honnête',
        photo: 'assets/img/studio.jpg',
        photoStyle: 'background-size:auto 800px;background-position:30% 100%;top:auto;height:800px;bottom:0;',
        voile: 'background:linear-gradient(180deg, #0A0A0A 0, #0A0A0A 600px, rgba(10,10,10,0) 830px, rgba(10,10,10,0) 960px, rgba(10,10,10,.96) 1170px);',
        citation: 'Ton budget définit ton point de départ, <em>pas tes chances de réussite.</em>',
        topCit: 290, taille: 78,
        corps: ["Ce qui fait réussir, c'est la méthode : la tienne, apprise sur le terrain, ou celle d'un système qui a fait ses preuves."],
        topCorps: 1050,
      },
      {
        type: 'cta', kick: 'Avant de partir',
        titre: 'Enregistre ce post.',
        corps: ["C'est la vraie grille de départ, sans rêve vendu."],
        main: 'Et dis-moi en commentaire : tu te verrais démarrer à quelle marche ?', topMain: 540,
        escalier: true, topEscalier: 720,
        bouton: 'Teste ton profil d’entrepreneur',
        rassure: '13 questions • 3 minutes • Résultat immédiat',
        topBouton: 960,
      },
    ],
  },
};
