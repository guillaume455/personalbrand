# Brief : Reel FORGE « Le voyant que tout le monde ignore » (AdBlue)

Brief validé par Guillaume le 17/12/2026. À monter en motion design, puis à décliner en 3 versions pour un test d'accroches en Reels d'essai.

## Pourquoi ce Reel

Le Reel « 3 moteurs » est le deuxième meilleur du compte (1 965 vues, contre 250 à 580 pour les autres Reels de conseil). Ce qui le distingue : un nom précis (PureTech, N47, TSI), un risque concret, de vraies photos de voitures. Ce Reel reprend exactement cette recette, sur un seul sujet : le voyant AdBlue.

Reprends le même pipeline, le même gabarit et le même système de sous-titres que pour le Reel « 3 moteurs ». Ne réinvente rien de ce qui existe déjà.

## Avant de monter

1. Fais l'inventaire de `rushes/adblue/` s'il existe : chaque fichier, son format, ce qu'il montre.
2. Propose à Guillaume la correspondance fichiers / plans, et signale ce qui manque.
3. Attends son feu vert avant le rendu final.

S'il n'y a aucune image réelle du message au tableau de bord, dis-le avant de monter. C'est l'image d'ouverture, on ne la remplace pas par une illustration sans son accord.

## Voix off (texte définitif, ne pas réécrire)

Ce voyant-là, tout le monde l'ignore. Jusqu'au jour où la voiture ne démarre plus.

Le voyant AdBlue. Ou UREA, selon les modèles.

Sur un diesel récent, quand il s'allume, un compte à rebours commence.
« Démarrage impossible dans 1 100 kilomètres. »

Et ce n'est pas une menace en l'air. À zéro, le moteur ne redémarre pas.

La plupart du temps, il suffit de refaire le plein d'AdBlue.

Mais sur les BlueHDi Peugeot, Citroën et DS, le voyant s'allume parfois réservoir plein.
Là, ce n'est plus un plein. C'est le réservoir qu'il faut changer.

Avant de prendre un de ces diesels en vente, je fais 3 choses.
Je mets le contact et je lis tous les messages.
Je demande si le réservoir AdBlue a déjà été remplacé, facture à l'appui.
Et je vérifie si la voiture a droit à la prise en charge du constructeur.

Ce n'est pas une mauvaise voiture.
Le vrai risque, c'est de la vendre sans le savoir.

Voix : la même que pour les Reels précédents (« GH v1 »). Si un fichier de voix off est présent dans `rushes/adblue/`, cale tout le montage dessus.

## Découpage

| Plan | Voix off | Image |
|---|---|---|
| 1 | « Ce voyant-là… ne démarre plus. » | Le vrai tableau de bord avec le voyant ou le message AdBlue, plein cadre, zoom lent. Première image du Reel, sans carton ni logo avant. |
| 2 | « Le voyant AdBlue. Ou UREA… » | Le pictogramme isolé, avec les deux libellés « AdBlue » et « UREA ». |
| 3 | « Sur un diesel récent… 1 100 kilomètres. » | Le message « Démarrage impossible dans 1 100 km » en grand, puis un compteur qui descend : 1 100, 800, 400, 0. |
| 4 | « Et ce n'est pas une menace… ne redémarre pas. » | Le compteur à 0, bouton de démarrage ou clé, rien ne se passe. |
| 5 | « La plupart du temps… plein d'AdBlue. » | Trappe AdBlue ou bidon, plan réel si disponible. Ton apaisé. |
| 6 | « Mais sur les BlueHDi… qu'il faut changer. » | Les trois marques en texte (Peugeot, Citroën, DS), « BlueHDi » mis en avant, jauge pleine et voyant toujours allumé. |
| 7 | « Avant de prendre… 3 choses. » | Un « 3 » en grand, puis les trois vérifications qui s'affichent une par une et se cochent. |
| 8 | « Ce n'est pas une mauvaise voiture… sans le savoir. » | Retour sur le tableau de bord. La phrase « Le vrai risque, c'est de la vendre sans le savoir » en grand, mot par mot. |
| Fin | (sans voix, 2 secondes) | Logo FORGE, « Guillaume Herbin, fondateur du programme FORGE », « Abonne-toi pour apprendre le métier ». |

## Les 3 versions pour le test d'accroches

Le Reel est le même dans les trois versions. Seule change l'accroche incrustée en grand sur les 3 premières secondes, par-dessus le plan 1 (jamais sur un fond noir).

| Version | Accroche incrustée |
|---|---|
| A | Démarrage impossible dans 1 100 km |
| B | Tu roules en BlueHDi ? Regarde ça |
| C | Le voyant que tout le monde ignore |

Même méthode que pour le lot 1 du test (Ferrari, 3 moteurs, Scotch, Porsche, 6 points) : incrustation sur les 3 premières secondes, métadonnées supprimées de chaque fichier.

## Charte FORGE

- Fond noir #0A0A0A, crème #F8F6F3, bronze #8B7355, police Fujecka. Jamais d'orange dans l'habillage (l'orange est la charte du compte perso, pas celle de FORGE).
- Les images réelles restent en couleur et lisibles, sans voile noir lourd.
- Sous-titres sur toute la durée, hors des zones masquées par l'interface Instagram.
- Sons du kit FORGE, discrets. Pas de musique sous droits.

## Interdits

- Aucune mention de BH, nulle part (image, texte, plaque, enseigne en arrière-plan : recadrer ou flouter).
- Aucun logo de constructeur. Les marques s'écrivent en texte.
- Aucune image de banque payante ni visuel généré par IA. Des photos sous licence Creative Commons sont acceptées, comme pour les 3 moteurs, avec les crédits listés dans la légende.
- Aucun prix de réparation : aucun chiffre fiable n'a été validé.
- Plaques d'immatriculation masquées.

## Livrables

Dans `exports/reel-voyant-adblue/` :

1. `reel-voyant-adblue-A.mp4`, `reel-voyant-adblue-B.mp4`, `reel-voyant-adblue-C.mp4` : 1080×1920, 30 images par seconde, H.264 + AAC, 60 secondes maximum, métadonnées supprimées.
2. `reel-voyant-adblue.mp4` : la version sans accroche incrustée, pour la publication normale de la version gagnante.
3. `cover.jpg` : 1080×1920. Le tableau de bord réel, titre « DÉMARRAGE IMPOSSIBLE DANS 1 100 KM », sous-titre « le voyant que tout le monde ignore », logo FORGE en bas. Tout le texte dans la zone centrale visible sur la grille du profil.
4. `voix-voyant-adblue.mp3` si la voix a été générée.
5. `legende.md` avec la légende ci-dessous, et les crédits photo s'il y en a.

## Légende

Ce voyant-là, tout le monde l'ignore. Jusqu'au jour où la voiture ne démarre plus. ⚠️

Le voyant AdBlue (ou UREA). Sur un diesel récent, quand il s'allume, un compte à rebours commence : « Démarrage impossible dans 1 100 km ».

La plupart du temps, un plein d'AdBlue suffit. Mais sur les BlueHDi Peugeot, Citroën et DS, il s'allume parfois réservoir plein.

Avant de prendre un de ces diesels en vente, je fais 3 choses :
1. Je mets le contact et je lis tous les messages.
2. Je demande si le réservoir AdBlue a déjà été remplacé, facture à l'appui.
3. Je vérifie si la voiture a droit à la prise en charge du constructeur.

Ce n'est pas une mauvaise voiture. Le vrai risque, c'est de la vendre sans le savoir.

Abonne-toi pour apprendre le métier. Le kit pour démarrer est en bio.

#adblue #bluehdi #diesel #voitureoccasion #peugeot #citroen #mecanique #forge

## C'est réussi si

- La première image est un vrai tableau de bord, et quelque chose bouge dès la première demi-seconde.
- On comprend le Reel sans le son.
- Aucun plan ne reste fixe plus de 3 secondes.
- Les trois versions sont identiques à l'image près, hors accroche des 3 premières secondes.
- Le Reel tient en 60 secondes. S'il dépasse, dis-le plutôt que d'accélérer la voix.

À la fin, dis à Guillaume quels fichiers tu as utilisés, lesquels tu as laissés de côté, et ce qui manquait.
