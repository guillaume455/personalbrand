# Résolutions 2027 · V2 Story Ads (15 s, 1080x1920)

La V1 (19 s) reste intacte dans `../f19-resolutions-2027`, pour l'A/B test.

- `reel.html` : tout le film. Le bloc **RÉGLAGES** en tête réunit les couleurs, les textes des variantes
  (accroche et chute, `[texte, 1 si couleur d'accent]`), les 5 résolutions, le CTA et tous les timings.
- `mix.py` : la table **SONS** associe chaque événement à un extrait (fichier, début, durée, niveau).
  Les instants viennent de `window.CUES`, calculés depuis les timings de `reel.html` : le son suit l'image.
- `bash render.sh` (ou `bash render.sh B`) : rend `../exports/reel-resolutions-2027-v2/forge-resolutions-2027-v2-{A,B,C,D}.mp4`.
- `FMT=45 bash render.sh` : versions 1080x1350 (suffixe `-4x5`). `COVER=1 bash render.sh` (avec ou sans `FMT=45`) : couvertures, image de l'accroche à 1,2 s.
- Ajouter une variante : une entrée dans `VARIANTES`, puis `bash render.sh E`.

Sons (dans `assets/audio/`, hors dépôt) : kit Envato FORGE (whoosh, impacts, clic) et enregistrements CC0 de
BigSoundBank (papier arraché, pages, feutre, horloge « Clock », stylo « Pen click »).
