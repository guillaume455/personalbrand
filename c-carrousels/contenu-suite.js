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
        type: 'page', kick: 'Promesse n°1', num: 1, centre: true, bande: 600, photo: IMG('b11.jpg'), photoStyle: 'background-position:50% 50%;',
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
        type: 'page', kick: 'Promesse n°3', num: 3, centre: true, bande: 620, photo: IMG('b26.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: '« Zéro risque. <em>Zéro stress.</em> »', taille: 110,
      },
      {
        type: 'page', kick: 'Réalité n°3', bande: 430, photo: IMG('b48.jpg'), photoStyle: 'background-position:50% 50%;',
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

  // 31/12 : Ferrari, ma pire marge
  ferrari: {
    slides: [
      {
        type: 'une', photo: IMG('export.jpg'), photoStyle: 'background-position:50% 40%;',
        voile: 'background:linear-gradient(180deg, rgba(10,10,10,.55) 0, rgba(10,10,10,0) 260px, rgba(10,10,10,0) 520px, #0A0A0A 900px);',
        titre: "Ma pire marge, c'est une <em>Ferrari.</em>", taille: 104,
        sous: "Pas une voiture compliquée à vendre. Le genre dont tout le monde pense qu'elle se revend toute seule.",
      },
      {
        type: 'page', bande: 760, photo: IMG('ph-interieur.jpg'), photoStyle: 'background-position:50% 45%;',
        titre: "Je l'achète. <em>Je suis content.</em>", taille: 86,
        corps: 'Achetée sur photos, avec le cœur.',
      },
      {
        type: 'page', bande: 700, photo: IMG('ph-moteur22.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'Puis le problème arrive.', taille: 86,
        corps: '<strong>Joint de culasse.</strong>',
        main: 'À partir de là, tout change.',
      },
      {
        type: 'page', kick: 'Ce qui suit', bande: 560, photo: IMG('b16.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'La voiture ne roule plus. <em>Elle attend.</em>', taille: 90,
        visuel: V.etapes(['Un diagnostic.', 'Puis une décision.', 'Puis des pièces.', "Puis un créneau d'atelier."]),
      },
      {
        type: 'page', kick: 'Le compteur tourne',
        titre: "Près d'un an <em>d'immobilisation.</em>", taille: 90,
        visuel: V.mois('Une voiture à l’arrêt, du capital bloqué'),
        corps: "Pendant ce temps, l'argent dort, les frais tournent.",
        main: "La marge calculée au départ n'existe déjà plus.",
      },
      {
        type: 'page', surTitre: 'Leçon n°1', bande: 560, photo: IMG('ph-badge.jpg'), photoStyle: 'background-position:50% 35%;',
        titre: "Une belle voiture n'est pas une <em>bonne affaire.</em>", taille: 80,
        corps: 'Ce sont deux choses différentes.',
      },
      {
        type: 'page', kick: 'Leçon n°2', num: 2, bande: 560, photo: IMG('b54.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'Le risque mécanique <em>fait la marge.</em>', taille: 92,
        corps: "Sur ce type de véhicule, ce n'est pas le prix d'achat qui fait la marge. <strong>C'est le risque mécanique.</strong>",
      },
      {
        type: 'page', surTitre: 'Leçon n°3', bande: 560, photo: IMG('carnet1.jpg'), photoStyle: 'background-position:50% 40%;',
        titre: "Le contrôle <em>avant</em> l'achat.", taille: 86,
        corps: 'Un contrôle sérieux coûte toujours moins cher que la réparation que tu découvres après.',
      },
      {
        type: 'page', bande: 720, photo: IMG('cta.jpg'), photoStyle: 'background-position:50% 55%;',
        titre: 'Je ne regrette pas de l’avoir achetée.', taille: 78,
        corps: "Elle m'a coûté cher. Mais elle m'a appris ce qu'<strong>aucune petite voiture</strong> ne m'aurait appris.",
      },
      {
        type: 'fin', kick: 'Avant ton prochain achat',
        titre: 'Enregistre ce post.',
        corps: 'Avant ton prochain achat, relis les trois points.',
        main: 'Et toi, quelle est la voiture qui t’a coûté le plus cher ?',
      },
    ],
  },

  // 01/01 : L'annonce que personne ne voulait (Porsche 997)
  annonce: {
    slides: [
      {
        type: 'une', photo: IMG('20140606_174216.jpg'), photoStyle: 'background-position:50% 55%;background-size:auto 1100px;',
        voile: 'background:linear-gradient(180deg, rgba(10,10,10,.5) 0, rgba(10,10,10,0) 240px, rgba(10,10,10,0) 560px, #0A0A0A 900px);',
        titre: "L'annonce que <em>personne</em> ne voulait.", taille: 100,
        sous: 'Des photos ratées. Un vendeur pressé. Et pourtant, une des meilleures affaires de mes débuts.',
      },
      {
        type: 'page', kick: "Ce que montrait l'annonce", bande: 420, photo: IMG('b39.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'Cinq raisons de <em>passer son chemin.</em>', taille: 86,
        visuel: V.puces(['Photos ratées.', 'Vendeur pressé.', 'Il connaissait mal sa voiture.', 'Impossible à avoir au téléphone.', 'Pas commercial pour un sou.'], 'croix'),
      },
      {
        type: 'page', kick: 'Regarde mieux',
        titre: 'Sauf que les cinq portaient sur <em>le vendeur.</em>', taille: 88,
        corps: "Sur la voiture, il n'y en avait <strong>aucun.</strong>",
        main: 'Zéro warning sur ce qui compte vraiment.',
      },
      {
        type: 'page', kick: 'Ce que disait le dossier',
        titre: 'Ce que disait <em>le dossier.</em>', taille: 90,
        visuel: V.puces(['Carnet à jour.', 'Contrôle technique vierge.', 'Rappel constructeur effectué.', 'Historique complet.'], 'check'),
      },
      {
        type: 'page', bande: 780, photo: IMG('20140530_170820.jpg'), photoStyle: 'background-position:40% 40%;',
        titre: "Ma première Porsche. <em>J'avais 25 ans.</em>", taille: 80,
        corps: 'Une 911 type 997 phase 2. Flat 6 3.6, 345 ch, boîte PDK.',
      },
      {
        type: 'page', bande: 620, photo: IMG('20140606_174128.jpg'), photoStyle: 'background-position:50% 60%;',
        titre: "Je l'ai gardée <em>deux ans.</em>", taille: 90,
        corps: 'Entretien courant, pneus, et c’est tout.',
        main: "Revendue plus cher que je ne l'avais payée.",
      },
      {
        type: 'page', kick: 'Plus de dix ans après',
        titre: "Et <em>aujourd'hui</em> ?", taille: 120,
        corps: 'Plus de dix ans plus tard, les mêmes s’affichent encore plus haut.',
        main: "Mais la vraie leçon n'est pas le chiffre.",
      },
      {
        type: 'page', kick: 'La leçon', bande: 470, photo: IMG('b17.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'La plupart éliminent une annonce sur sa <em>présentation.</em>', taille: 80,
        visuel: V.colonnes([['La plupart', 'Regardent les photos.'], ['Moi', '<strong>Je vérifie le dossier.</strong>']]),
        main: "Une mauvaise annonce n'est pas une mauvaise voiture.",
      },
      {
        type: 'page', bande: 600, photo: IMG('20140606_174224.jpg'), photoStyle: 'background-position:50% 65%;',
        titre: 'Les bonnes affaires sont presque toujours <em>là.</em>', taille: 82,
        corps: 'Dans les annonces que les autres ne prennent pas la peine d’ouvrir.',
      },
      {
        type: 'fin', kick: 'Ta prochaine recherche',
        titre: 'Enregistre ce post.',
        corps: 'Ouvre les annonces que les autres ignorent.',
        main: 'Tu serais allé voir cette annonce, toi ?',
      },
    ],
  },

  // 02/01 : Rotation
  rotation: {
    slides: [
      {
        type: 'une', photo: IMG('parc3.jpg'), photoStyle: 'background-position:40% 50%;background-size:auto 1000px;',
        voile: 'background:linear-gradient(180deg, rgba(10,10,10,.6) 0, rgba(10,10,10,.1) 260px, rgba(10,10,10,.2) 480px, #0A0A0A 840px);',
        titre: "La plus grosse marge n'est pas toujours <em>la meilleure affaire.</em>", taille: 80,
        sous: "Ce qui compte, c'est combien de fois ton argent tourne dans l'année.",
      },
      {
        type: 'page', kick: 'Le piège',
        titre: 'Une grosse marge <em>sur une voiture…</em>', taille: 90,
        corps: "…peut rapporter moins sur l'année que <strong>trois petites autos qui tournent vite.</strong>",
        visuel: V.vignettes([[IMG('mustang.jpg'), '1 grosse marge'], [IMG('golf.jpg'), 'Petite marge'], [IMG('fiat.jpg'), 'Petite marge'], [IMG('mini.jpg'), 'Petite marge']]),
      },
      {
        type: 'page', kick: 'Le vrai sujet',
        titre: 'Le vrai sujet : <em>la rotation.</em>', taille: 96,
        corps: 'Pas seulement la marge. <strong>La rotation de ta trésorerie.</strong>',
        visuel: V.cycle(['Acheter', 'Vendre', 'Replacer']),
      },
      {
        type: 'page', kick: 'Question n°1', num: 1,
        titre: 'Combien de fois ton argent <em>revient.</em>', taille: 104,
      },
      {
        type: 'page', kick: 'Question n°2', num: 2, bande: 600, photo: IMG('b37.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'Combien de fois tu peux <em>le replacer.</em>', taille: 104,
      },
      {
        type: 'page', kick: 'Question n°3', num: 3, bande: 600, photo: IMG('b84.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'Combien de temps <br>il reste <em>bloqué.</em>', taille: 104,
        main: "Une voiture qui dort, c'est de l'argent qui ne travaille pas.",
      },
      {
        type: 'page', bande: 560, photo: IMG('parc1.jpg'), photoStyle: 'background-position:50% 55%;',
        titre: 'Au démarrage, <em>privilégie :</em>', taille: 86,
        visuel: V.puces(['Des véhicules liquides.', 'Faciles à revendre.', 'Avec un risque mécanique maîtrisable.'], 'check'),
      },
      {
        type: 'page', decoupe: IMG('guillaume-forge.png'), decoupeStyle: 'height:900px;right:-200px;',
        kick: 'Garde le cap', fluxStyle: 'right:420px;',
        titre: 'Tu construis <em>un business.</em>', taille: 100,
        main: 'Pas une collection.',
      },
      {
        type: 'fin', kick: 'Avant ton prochain achat',
        titre: 'Enregistre ce post.',
        corps: 'Enregistre ce post avant ton prochain achat.',
        main: 'Et toi, tu préfères une grosse marge ou une rotation rapide ?',
      },
    ],
  },

  // 04/01 : Reprise
  reprise: {
    slides: [
      {
        type: 'une', photo: IMG('parc2.jpg'), photoStyle: 'background-position:50% 50%;background-size:auto 1000px;',
        voile: 'background:linear-gradient(180deg, rgba(10,10,10,.6) 0, rgba(10,10,10,.1) 260px, rgba(10,10,10,.2) 460px, #0A0A0A 820px);',
        visuel: V.duel([{ tag: 'Acheteur A', titre: 'Comptant' }, { tag: 'Acheteur B', titre: 'Avec reprise' }]),
        titre: 'Deux acheteurs pour la même voiture. <em>Lequel tu choisis ?</em>', taille: 80,
      },
      {
        type: 'page', kick: 'Acheteur A',
        visuelAvant: V.duel([{ tag: 'Acheteur A', titre: 'Comptant', on: true }, { tag: 'Acheteur B', titre: 'Avec reprise', off: true }]),
        titre: 'Le premier <em>paie comptant.</em>', taille: 96,
        corps: 'Rien à reprendre. Simple.',
      },
      {
        type: 'page', kick: 'Acheteur B',
        visuelAvant: V.duel([{ tag: 'Acheteur A', titre: 'Comptant', off: true }, { tag: 'Acheteur B', titre: 'Avec reprise', on: true }]),
        titre: 'Le second achète <em>au même prix…</em>', taille: 92,
        corps: '…mais avec <strong>sa voiture en reprise.</strong>',
      },
      {
        type: 'page', kick: 'Le réflexe', bande: 580, photo: IMG('b55.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'Beaucoup de débutants prennent <em>le premier.</em>', taille: 88,
        corps: "Et se félicitent d'avoir fait simple.",
        main: "C'est souvent le second qui rapporte le plus.",
      },
      {
        type: 'page', bande: 520, photo: IMG('golf.jpg'), photoStyle: 'background-position:50% 60%;',
        titre: "Une reprise n'est pas <em>une contrainte.</em>", taille: 82,
        corps: "C'est une deuxième voiture qui rentre, <strong>à un prix que tu fixes toi,</strong> avec une marge que tu connais à l'avance.",
      },
      {
        type: 'page', kick: 'Un seul rendez-vous', bande: 480, photo: IMG('b15.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'Une vente, et du stock <em>dans le même rendez-vous.</em>', taille: 92,
        visuel: V.equation(['1 rendez-vous', '=', '1 vente', '+', '1 voiture en stock']),
      },
      {
        type: 'page', kick: 'Les conditions', bande: 520, photo: IMG('b63.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'À deux <em>conditions.</em>', taille: 104,
        visuel: V.puces(['Tu estimes la reprise au <strong>prix du marché réel,</strong> pas au prix qui fait plaisir au client.', 'Tu sais déjà <strong>comment et où</strong> tu la revendras.'], 'num'),
      },
      {
        type: 'page', kick: 'Tout se joue là',
        titre: 'Mal estimée, une reprise <em>efface ta marge.</em>', taille: 84,
        main: 'Bien estimée, elle la double.',
      },
      {
        type: 'page', decoupe: IMG('guillaume-forge.png'), decoupeStyle: 'height:900px;right:-200px;',
        kick: 'Le cœur du métier', fluxStyle: 'right:420px;',
        titre: 'Le vrai cœur <em>du métier ?</em>', taille: 96,
        corps: '<strong>Savoir estimer.</strong>',
        main: 'Pas savoir négocier.',
      },
      {
        type: 'fin', kick: 'Avant ta prochaine reprise',
        titre: 'Enregistre ce post.',
        corps: 'Avant ta prochaine reprise, relis ce post.',
        main: 'Et toi, tu aurais choisi quel acheteur ?',
      },
    ],
  },

  // 05/01 : Acheter ou vendre sans acheter
  acheter: {
    slides: [
      {
        type: 'une', photo: IMG('parc4.jpg'), photoStyle: 'background-position:50% 50%;background-size:auto 1000px;',
        voile: 'background:linear-gradient(180deg, rgba(10,10,10,.6) 0, rgba(10,10,10,.1) 260px, rgba(10,10,10,.2) 460px, #0A0A0A 820px);',
        visuel: V.duel([{ tag: 'Modèle 1', titre: 'Acheter' }, { tag: 'Modèle 2', titre: 'Vendre sans acheter' }]),
        titre: 'Acheter, ou vendre <em>sans acheter ?</em>', taille: 92,
        sous: 'Ce ne sont pas deux variantes du même métier. Ce sont deux logiques d’argent opposées.',
      },
      {
        type: 'page', kick: 'Modèle 1 : le marchand', num: 1, bande: 560, photo: IMG('b31.jpg'), photoStyle: 'background-position:50% 30%;',
        titre: 'Le marchand achète <br><em>la voiture.</em>', taille: 96,
        visuel: V.etapes(['Il la paie.', 'Il la porte.', 'Il la prépare.', 'Il la revend.']),
        main: 'Son capital travaille. Son risque aussi.',
      },
      {
        type: 'page', kick: 'Modèle 1 : le marchand', bande: 620, photo: IMG('b16.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'Son <em>risque ?</em>', taille: 120,
        visuel: V.chips(['La décote.', "L'immobilisation.", 'Les frais.', 'Le SAV.']),
      },
      {
        type: 'page', kick: 'Modèle 2 : vendre sans acheter', num: 2, bande: 600, photo: IMG('b73.jpg'), photoStyle: 'background-position:50% 35%;',
        titre: "L'autre vend <em>sans acheter.</em>", taille: 100,
        corps: 'Il vend la voiture pour son propriétaire et <strong>se rémunère à la commission.</strong>',
      },
      {
        type: 'page', kick: 'Modèle 2 : vendre sans acheter', bande: 600, photo: IMG('b53.jpg'), photoStyle: 'background-position:50% 35%;',
        titre: 'Pas de stock <em>à financer.</em>', taille: 100,
        corps: 'Pas de trésorerie bloquée.',
        main: 'Mais tout repose sur sa capacité à rentrer des mandats et à vendre vraiment.',
      },
      {
        type: 'page', kick: 'En une phrase', bande: 560, photo: IMG('b24.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'Dit <em>autrement :</em>', taille: 110,
        visuel: V.colonnes([['Chez le marchand', "C'est <strong>l'argent</strong> qui travaille."], ['Quand tu vends sans acheter', "C'est <strong>le commercial.</strong>"]]),
      },
      {
        type: 'page', kick: 'Pas de gagnant', bande: 560, photo: IMG('b69.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: "Aucun des deux n'est <em>meilleur.</em>", taille: 96,
        corps: 'Ils ne demandent ni le même capital, ni les mêmes compétences, ni le même tempérament.',
        visuel: V.chips(['Capital', 'Compétences', 'Tempérament']),
      },
      {
        type: 'page', bande: 760, photo: IMG('bureau-636.webp'), photoStyle: 'background-position:50% 22%;',
        titre: "Moi, j'ai démarré en <em>vendant sans acheter.</em>", taille: 78,
        corps: "C'était le seul modèle compatible avec mes moyens de l'époque.",
      },
      {
        type: 'page', kick: 'La bonne question', bande: 460, photo: IMG('b30.jpg'), photoStyle: 'background-position:50% 50%;',
        titre: 'La bonne question n’est pas «&nbsp;lequel <em>rapporte le plus</em>&nbsp;».', taille: 80,
        corps: 'C’est « lequel correspond à ce que tu as aujourd’hui : <strong>du capital, ou du temps et du réseau ?</strong> ».',
        visuel: V.duel([{ tag: 'Option 1', titre: 'Du capital' }, { tag: 'Option 2', titre: 'Du temps et du réseau' }]),
      },
      {
        type: 'fin', kick: 'Ton modèle',
        titre: 'Enregistre ce post.',
        corps: 'Choisis le modèle qui colle à ce que tu as.',
        main: 'Et toi, tu te verrais plutôt acheter ou vendre sans acheter ?',
      },
    ],
  },
});
