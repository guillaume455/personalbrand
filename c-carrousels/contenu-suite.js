// Les 6 carrousels suivants. Textes relevés sur les visuels publiés (dossier Drive
// « Carrousels FORGE dégradé - prêts Insta »), seul le visuel change.
const V = VISUELS;
const IMG = (f) => `assets/img/${f}`;

Object.assign(CARROUSELS, {

  // 30/12 : 3 promesses qui doivent te faire fuir une formation auto
  promesses: {
    slides: [
      {
        type: 'une',
        decoupe: IMG('guillaume-forge.png'), decoupeStyle: 'height:1000px;right:-230px;',
        fluxStyle: 'right:470px;',
        taille: 80,
        titre: '3 promesses qui doivent te <em>faire fuir</em> une formation auto.',
        sous: '16 ans dans le métier. Je les entends toutes les semaines.',
      },
      {
        type: 'page', kick: 'Avant de commencer',
        titre: "L'achat-revente auto est à la mode. Les formations aussi.",
        corps: 'Certaines sont sérieuses. <strong>D\'autres vendent du rêve.</strong>',
        visuel: V.chips(['« Achète pas cher, revends le double »', '« La seule et unique méthode »', '« Zéro risque. Zéro stress. »']),
        main: 'Voici comment faire la différence.',
      },
      {
        type: 'page', kick: 'Promesse n°1', num: 1, centre: true,
        titre: '« Achète pas cher, <em>revends le double.</em> »', taille: 100,
        main: "Le chiffre qu'on te montre. Pas celui qui te reste.",
        fluxStyle: 'right:80px;',
      },
      {
        type: 'page', kick: 'Réalité n°1',
        titre: "Entre l'achat et la vente, il y a :",
        visuel: V.puces(['la TVA sur la marge', 'la remise en état', 'les garanties', "l'immobilisation", 'les annonces', 'ta structure'], 'moins'),
        main: 'Le calcul complet est dans mon carrousel précédent.',
      },
      {
        type: 'page', kick: 'Promesse n°2', num: 2, centre: true,
        titre: '« La seule et <em>unique</em> méthode. »', taille: 100,
        main: 'Méfie-toi de tout ce qui est « unique ».',
      },
      {
        type: 'page', kick: 'Réalité n°2',
        titre: "Il n'y a pas <em>une</em> méthode.",
        corps: 'Il y a plusieurs métiers :',
        visuel: V.chips(['Achat-revente', 'Dépôt-vente', 'Intermédiation', 'Import'])
          + '<div class="corps">Le bon dépend de <strong>ton capital, ton temps et ta situation.</strong></div>',
        main: "Celui qui n'en connaît qu'un te vend le sien.",
      },
      {
        type: 'page', kick: 'Promesse n°3', num: 3, centre: true,
        titre: '« Zéro risque. <em>Zéro stress.</em> »', taille: 110,
      },
      {
        type: 'page', kick: 'Réalité n°3',
        titre: "Vendre des voitures, c'est engager ta responsabilité :", taille: 72,
        visuel: V.puces(['garantie de conformité', 'vices cachés', 'clients mécontents', 'voitures qui dorment'], 'alerte')
          + '<div class="corps">Le risque ne disparaît pas. <strong>Il se prévoit.</strong></div>',
        main: "Zéro risque, ça n'existe que dans une pub.",
      },
      {
        type: 'page', kick: 'À exiger', bande: 470,
        photo: IMG('guillaume-canape.jpg'), photoStyle: 'background-position:50% 30%;',
        titre: "Ce qu'il faut exiger à la place :", taille: 70,
        visuel: V.puces(['<strong>Des chiffres complets,</strong> charges comprises.', '<strong>Des parcours réels,</strong> avec des noms et des visages vérifiables.', "<strong>Quelqu'un qui a vendu des milliers de voitures,</strong> pas seulement des formations."], 'check'),
      },
      {
        type: 'fin', kick: 'À toi',
        titre: 'Tu en as entendu une 4e ?', taille: 96,
        corps: 'Balance-la en commentaire, je la rajoute à la liste.',
        main: "Et si tu hésites encore à te lancer, commence par savoir si ce métier est fait pour toi.",
      },
    ],
  },
});
