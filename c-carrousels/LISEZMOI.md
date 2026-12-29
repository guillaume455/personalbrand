# Carrousels Instagram FORGE (refonte des visuels)

Format 1080 x 1350. Les textes sont dans `contenu.js`, les mises en page dans `gabarits.js`.

- Aperçu d'une slide : `python3 -m http.server 8774` dans ce dossier, puis
  `http://127.0.0.1:8774/carrousel.html?c=combien&s=1`.
- Export : `node render.mjs combien` écrit les PNG dans `../exports/carrousels/combien/`.
- Les photos de `assets/img/` viennent de la banque d'images (licence Envato) : elles ne sont pas
  versionnées. `etiquette.jpg` = blank-brown-tag…, `parc.jpg` = close-up-of-cars-parked-in-a-row….
