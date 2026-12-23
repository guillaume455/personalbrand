# Brief : Reel FORGE « Devine la marge » n°2 (Jeep Wrangler)

Brief validé par Guillaume le 23/12/2026. Deuxième épisode du format « Devine la marge ». Même gabarit que l'épisode 1 (voir `briefs/reel-hummer-devine-la-marge.md`) : vignette encadrée, étiquettes de prix, compte à rebours, calcul ligne par ligne. Ne recrée rien, réutilise.

## Ce qui change par rapport au Hummer

Le Hummer montrait « belle marge, mais argent immobilisé ». Celui-ci ajoute une leçon : l'écart entre le prix d'achat et le prix de vente n'est pas ce que le vendeur gagne. La TVA sur la marge passe d'abord. C'est le moment fort du Reel, il doit se voir.

## Les chiffres (vérifiés avec Guillaume)

| Ligne | Montant |
|---|---|
| Achat | 43 500 € |
| Vente | 53 494 € |
| Écart | 9 994 € |
| TVA sur la marge | 1 665 € |
| Transport | 150 € |
| Marge finale | 8 179 € |
| Délai | 21 jours |

Aucune révision : la voiture sortait de révision chez son précédent propriétaire, consommables et pneus comme neufs.

## Les images (dans `rushes/jeep/`)

Les photos sont déposées par Guillaume. Avant de monter :

1. Fais l'inventaire de `rushes/jeep/` : chaque fichier, sa taille, ce qu'il montre.
2. Si le dossier est vide, arrête-toi et dis-le. On ne remplace pas par une photo d'un autre Wrangler.
3. Toute photo de moins de 900 px de large se traite en vignette encadrée, jamais en plein cadre.
4. Recadre ou floute toute plaque d'immatriculation, et toute enseigne ou logo d'entreprise visible à l'arrière-plan.

## Voix off (texte définitif, ne pas réécrire)

Un Jeep Wrangler Unlimited Overland. 2 litres turbo, 272 chevaux, fin 2018.

Je l'ai payé 43 500 euros.

Il sortait de révision, pneus comme neufs. Rien à refaire.

21 jours plus tard, il était vendu.

À ton avis, combien ?

(silence, compte à rebours 3, 2, 1)

53 494 euros.

Presque 10 000 euros d'écart, en trois semaines.

Sauf que je n'ai pas gagné 10 000 euros.

La TVA sur la marge : 1 665 euros pour l'État.

Le transport : 150 euros.

Il reste 8 179.

Et pour les gagner, j'ai d'abord dû sortir 43 500 euros.

Vendre la même voiture sans l'acheter : zéro euro sorti, zéro risque.

Moi, c'est Guillaume Herbin, fondateur du programme FORGE.

Voix : « GH v1 ». Si un fichier de voix off est présent dans `rushes/jeep/`, cale tout le montage dessus.

## Découpage

| Plan | Voix off | Image |
|---|---|---|
| 1 | « Un Jeep Wrangler… fin 2018. » | La meilleure photo extérieure, plein cadre si elle est assez grande, zoom lent. Première image du Reel. « 2.0 T », « 272 ch », « 11/2018 » apparaissent un par un. |
| 2 | « Je l'ai payé 43 500 euros. » | Étiquette « ACHAT : 43 500 € » qui se pose en grand. |
| 3 | « Il sortait de révision… Rien à refaire. » | Photo de détail si disponible (roue, intérieur). Trois lignes qui se cochent : « Révision : faite », « Pneus : comme neufs », « Remise en état : 0 € ». |
| 4 | « 21 jours plus tard, il était vendu. » | Barre de 21 jours qui se remplit vite. Tampon « VENDU ». |
| 5 | « À ton avis, combien ? » puis compte à rebours | Photo en vignette. « PRIX DE VENTE : ? ». Compte à rebours 3, 2, 1 en très grand. |
| 6 | « 53 494 euros. » | Le « ? » devient « 53 494 € », compteur qui monte depuis 43 500. |
| 7 | « Presque 10 000 euros d'écart… » | « + 9 994 € » en très grand, en crème. |
| 8 | « Sauf que je n'ai pas gagné 10 000 euros. » | Le 9 994 se fige, léger tremblement, un trait le barre. |
| 9 | « La TVA sur la marge… Il reste 8 179. » | Calcul ligne par ligne : 9 994, « TVA sur la marge : moins 1 665 », « Transport : moins 150 ». Le total descend en compteur jusqu'à « 8 179 € », en bronze. |
| 10 | « Et pour les gagner… 43 500 euros. » | Le 8 179 rétrécit. « 43 500 € SORTIS D'ABORD » prend tout l'écran. |
| 11 | « Vendre la même voiture sans l'acheter… » | Deux colonnes : « En l'achetant : 43 500 € sortis » et « Sans l'acheter : 0 € sorti ». |
| Fin | « Moi, c'est Guillaume Herbin… » | Logo FORGE, signature, « Abonne-toi pour apprendre le métier ». |

## Les versions pour le test d'accroches

Accroche incrustée sur les 3 premières secondes, par-dessus le plan 1.

| Version | Accroche incrustée |
|---|---|
| A | 43 500 € ce Jeep Wrangler. Devine la marge. |
| B | 10 000 € d'écart en 21 jours. Devine ce qu'il me reste. |
| C | Acheté, revendu en 21 jours. Combien j'ai gagné ? |

Une seule version publiée par jour en Reel d'essai.

## Charte, interdits, livrables

Identiques à l'épisode 1 (`briefs/reel-hummer-devine-la-marge.md`), avec ces adaptations :

- Aucun prix neuf affiché : aucun chiffre n'a été vérifié pour cette version.
- « Jeep » et « Wrangler » s'écrivent en texte, sans logo.
- Livrables dans `exports/reel-jeep-devine-la-marge/` : `reel-jeep-A.mp4`, `reel-jeep-B.mp4`, `reel-jeep-C.mp4`, `reel-jeep.mp4`, `cover.jpg` (titre « DEVINE LA MARGE », sous-titre « Jeep Wrangler, payé 43 500 € », mention « n°2 »), `voix-jeep.mp3`, `legende.md`.
- 45 secondes maximum. Le prix de vente n'apparaît nulle part avant la fin du compte à rebours.

## Légende

Payé 43 500 €. Revendu 21 jours plus tard. Devine la marge. 💰

Un Jeep Wrangler Unlimited Overland de fin 2018, 2.0 turbo 272 ch. Il sortait de révision, pneus comme neufs : rien à refaire.

Revendu 53 494 €. Presque 10 000 € d'écart.

Mais l'écart n'est pas la marge. La TVA sur la marge : 1 665 €. Le transport : 150 €. Il reste 8 179 €.

Et pour les gagner, il a fallu sortir 43 500 € d'abord.

C'est pour ça qu'on peut aussi vendre des voitures sans les acheter.

Abonne-toi pour apprendre le métier. Le kit pour démarrer est en bio.

#jeep #wrangler #jeepwrangler #achatrevente #voitureoccasion #venteautomobile #vendresansacheter #forge

À la fin, dis à Guillaume quels fichiers tu as utilisés et ce qui manquait.
