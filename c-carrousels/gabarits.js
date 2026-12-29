// Gabarits des slides. Chaque slide de contenu.js a un "type" qui choisit une fonction ci-dessous.
// Toutes les mesures sont en pixels sur la toile 1080 x 1350 (format 4:5 Instagram).

const LOGO = 'assets/logo/forge-logo-complet-pour-fond-sombre.svg';

function cadre(C, n, interieur, opts = {}) {
  const total = C.slides.length;
  const prog = opts.sansProg ? '' :
    `<div class="prog">${Array.from({ length: total }, (_, i) => `<i class="${i < n ? 'on' : ''}"></i>`).join('')}</div>`;
  const kick = opts.kick ? `<div class="kick">${opts.kick}</div>` : '';
  const droite = n < total
    ? `<div class="glisse">Glisse <b>→</b></div>`
    : `<div class="site">programme-forge.fr</div>`;
  return `<div class="slide ${opts.classe || ''}">${opts.fond || ''}${prog}${kick}${interieur}
    <div class="pied"><img src="${LOGO}" alt="FORGE">${droite}</div></div>`;
}

const AVA = 'assets/img/avatar.jpg';
// Phrase manuscrite signée : la tête de Guillaume à gauche, comme une annotation de sa main.
const note = (top, t, nom) => `<div class="bloc note" style="top:${top}px"><img class="ava" src="${AVA}" alt=""><div>${nom ? `<div class="nom">${nom}</div>` : ''}<div class="main">${t}</div></div></div>`;

const paras = (t) => (Array.isArray(t) ? t : [t]).map((p) => `<p>${p}</p>`).join('');

// ---------------------------------------------------------------- escalier des 4 modèles
// actif : 1 à 4 (0 = aucun mis en avant). Les marches montent de gauche à droite.
function escalier(noms, actif, opts = {}) {
  const L = opts.largeur || 920, H = opts.hauteur || 190, gap = 10;
  const w = (L - gap * 3) / 4;
  const marches = noms.map((nom, i) => {
    const h = H * (0.46 + 0.18 * i);
    const etat = actif === 0 ? 'neutre' : i + 1 === actif ? 'actif' : i + 1 < actif ? 'passe' : 'futur';
    return `<div class="marche ${etat}" style="left:${i * (w + gap)}px;width:${w}px;height:${h}px">
      <span class="num">${i + 1}</span><span class="nom">${nom}</span></div>`;
  }).join('');
  return `<div class="escalier" style="width:${L}px;height:${H}px">${marches}</div>`;
}

// ---------------------------------------------------------------- jauge en 4 segments
function jauge(label, niveau, legende) {
  const seg = [1, 2, 3, 4].map((i) => `<i class="${i <= niveau ? 'on' : ''}"></i>`).join('');
  return `<div class="jauge"><div class="jl">${label}</div><div class="js">${seg}</div><div class="jg">${legende}</div></div>`;
}

const GABARITS = {

  // Couverture avec photo plein cadre
  couverture(C, s, n) {
    const fond = `<div class="photo" style="background-image:url(${s.photo});${s.photoStyle || ''}"></div>
      <div class="voile" style="${s.voile || ''}"></div>${s.surPhoto || ''}`;
    return cadre(C, n, `
      ${s.auteur ? `<div class="auteur"><img src="${AVA}" alt=""><div><b>Guillaume Herbin</b><span>${s.auteur}</span></div></div>` : ''}
      <div class="bloc" style="top:${s.top || 150}px"><div class="titre" style="font-size:${s.taille || 96}px">${s.titre}</div></div>
      <div class="bloc" style="bottom:150px;right:${s.droite || 80}px"><div class="corps" style="font-size:32px">${paras(s.sous)}</div></div>`,
    { fond, kick: s.kick, sansProg: true, classe: 'couv' });
  },

  // Deux phrases toutes faites, barrées
  mythes(C, s, n) {
    const cartes = s.phrases.map((p, i) => `<div class="mythe" style="transform:rotate(${i ? 1.2 : -1.4}deg)">
      <span class="guil">«</span>${p}<span class="guil">»</span><svg class="barre" viewBox="0 0 800 60" preserveAspectRatio="none"><path d="M6 40 C 200 22, 420 38, 794 18" /></svg>
      <span class="tampon">FAUX</span></div>`).join('');
    return cadre(C, n, `
      <div class="bloc" style="top:170px"><div class="titre">${s.titre}</div></div>
      <div class="bloc" style="top:400px">${cartes}</div>
      <div class="bloc corps" style="top:${s.topCorps || 800}px">${paras(s.corps)}</div>`, { kick: s.kick });
  },

  // Un des 4 modèles : grand numéro, texte, jauge, escalier
  modele(C, s, n) {
    const fond = s.photo ? `<div class="photo" style="background-image:url(${s.photo});${s.photoStyle || ''}"></div><div class="voile" style="${s.voile || ''}"></div>` : '';
    const lignes = s.lignes ? `<div class="lignes">${s.lignes.map(([a, b]) => `<div><span>${a}</span>${b}</div>`).join('')}</div>` : '';
    return cadre(C, n, `
      <div class="grand-num">${s.num}</div>
      <div class="bloc" style="top:170px;right:300px"><div class="titre" style="font-size:${s.taille || 84}px">${s.titre}</div></div>
      <div class="bloc corps" style="top:${s.topCorps || 420}px">${lignes}${paras(s.corps || [])}</div>
      ${s.main ? note(s.topMain, s.main) : ''}
      <div class="bloc" style="top:${s.topJauge || 935}px">${jauge(...s.jauge)}</div>
      <div class="bloc" style="top:990px">${escalier(C.marches, s.num)}</div>`,
    { kick: s.kick, fond });
  },

  // Budget : barre lancement + réserve hachurée
  coussin(C, s, n) {
    return cadre(C, n, `
      <div class="bloc" style="top:170px"><div class="titre">${s.titre}</div></div>
      <div class="bloc" style="top:430px">
        <div class="budget"><div class="b1"><span>${s.barre[0]}</span></div><div class="b2"><span>${s.barre[1]}</span></div></div>
        <div class="main fleche" style="left:${s.flecheX || 560}px">${s.etiquette}<svg viewBox="0 0 120 90"><path d="M10 80 C 40 70, 70 50, 96 12" /><path d="M78 16 L97 10 L98 31" /></svg></div>
      </div>
      <div class="bloc corps" style="top:720px">${paras(s.corps)}</div>
      ${note(s.topMain || 1090, s.main)}`, { kick: s.kick });
  },

  // Liste numérotée
  liste(C, s, n) {
    const items = s.items.map((t, i) => `<div class="item"><span>${String(i + 1).padStart(2, '0')}</span>${t}</div>`).join('');
    return cadre(C, n, `
      <div class="bloc" style="top:170px"><div class="titre">${s.titre}</div></div>
      <div class="bloc liste" style="top:${s.topListe || 410}px">${items}</div>
      <div class="bloc corps" style="top:${s.topCorps || 860}px">${paras(s.corps)}</div>
      ${note(s.topMain || 1040, s.main)}`, { kick: s.kick });
  },

  // Grande citation
  citation(C, s, n) {
    const fond = s.photo ? `<div class="photo" style="background-image:url(${s.photo});${s.photoStyle || ''}"></div><div class="voile" style="${s.voile || ''}"></div>` : '';
    return cadre(C, n, `
      <div class="guillemet">“</div>
      <div class="bloc cit" style="top:${s.topCit || 300}px;font-size:${s.taille || 80}px">${s.citation}</div>
      <div class="bloc corps" style="top:${s.topCorps || 800}px">${paras(s.corps)}</div>
      ${s.signature ? `<div class="bloc main" style="top:${s.topSig || 1080}px;text-align:right">${s.signature}</div>` : ''}`, { kick: s.kick, fond });
  },

  // Dernière slide : enregistrer, commenter, test
  cta(C, s, n) {
    return cadre(C, n, `
      <svg class="signet" viewBox="0 0 64 80"><path d="M6 4 H58 V76 L32 56 L6 76 Z"/></svg>
      <div class="bloc" style="top:300px"><div class="titre" style="font-size:100px">${s.titre}</div></div>
      <div class="bloc corps" style="top:430px">${paras(s.corps)}</div>
      ${note(s.topMain || 560, s.main, 'Guillaume Herbin')}
      ${s.escalier ? `<div class="bloc" style="top:${s.topEscalier || 720}px">${escalier(C.marches, 0, { hauteur: 190 })}</div>` : ''}
      <div class="bloc" style="top:${s.topBouton || 960}px"><div class="bouton">${s.bouton}</div><div class="rassure">${s.rassure}</div></div>`,
    { kick: s.kick, classe: 'fin' });
  },
};

function rendre(C, n) {
  const s = C.slides[n - 1];
  return GABARITS[s.type](C, s, n);
}

// Styles propres aux gabarits
document.head.insertAdjacentHTML('beforeend', `<style>
  .photo { position: absolute; inset: 0; z-index: 1; background-size: cover; background-position: center; }
  .voile { position: absolute; inset: 0; z-index: 1; background: linear-gradient(180deg, rgba(10,10,10,.82) 0%, rgba(10,10,10,.25) 40%, rgba(10,10,10,.25) 62%, rgba(10,10,10,.92) 100%); }
  .sur-etiquette { position: absolute; z-index: 2; left: 590px; top: 255px; width: 250px; text-align: center; transform: rotate(6deg);
    font: 700 330px/1 Caveat; color: rgba(40,28,18,.82); mix-blend-mode: multiply; }
  .note { display: flex; align-items: center; gap: 24px; }
  .note .ava { width: 84px; height: 84px; border-radius: 50%; object-fit: cover; flex: none; border: 3px solid var(--bronzeL); }
  .note .nom { font: 600 22px/1 Inter; color: var(--creme); margin-bottom: 6px; }
  .auteur { position: absolute; left: 80px; top: 92px; z-index: 5; display: flex; align-items: center; gap: 20px; }
  .auteur img { width: 92px; height: 92px; border-radius: 50%; object-fit: cover; border: 3px solid var(--bronzeL); }
  .auteur b { display: block; font: 600 30px/1.1 Inter; color: var(--creme); }
  .auteur span { display: block; margin-top: 6px; font: 400 23px/1.2 Inter; color: var(--texte); }
  .couv .titre { text-shadow: 0 4px 30px rgba(0,0,0,.5); }

  .mythe { position: relative; margin-bottom: 34px; padding: 34px 40px; border: 2px solid rgba(248,246,243,.16); border-radius: 18px;
    background: rgba(248,246,243,.04); font: 400 35px/1.2 Inter; color: rgba(248,246,243,.62); padding-right: 170px; white-space: nowrap; }
  .mythe .guil { color: var(--bronzeL); margin: 0 10px; }
  .mythe .barre { position: absolute; left: 24px; top: 40px; width: calc(100% - 200px); height: 60px; overflow: visible; }
  .mythe .barre path { fill: none; stroke: var(--bronzeL); stroke-width: 7; stroke-linecap: round; }
  .mythe .tampon { position: absolute; right: 30px; top: 50%; transform: translateY(-50%) rotate(-8deg); padding: 8px 16px 4px;
    border: 4px solid var(--bronzeL); border-radius: 8px; font: 800 34px/1 Fujecka; color: var(--bronzeL); letter-spacing: .06em; }

  .grand-num { position: absolute; right: 60px; top: 120px; z-index: 2; font: 800 330px/1 Fujecka; color: transparent;
    -webkit-text-stroke: 3px rgba(179,150,116,.55); }

  .lignes div { margin-bottom: 22px; }
  .lignes span { display: block; font: 600 22px/1 Inter; letter-spacing: .2em; color: var(--bronzeL); margin-bottom: 10px; }

  .jauge { display: flex; align-items: center; gap: 22px; }
  .jauge .jl { font: 600 20px/1.2 Inter; letter-spacing: .16em; text-transform: uppercase; color: var(--doux); width: 190px; }
  .jauge .js { display: flex; gap: 6px; }
  .jauge .js i { width: 54px; height: 16px; border-radius: 3px; background: rgba(248,246,243,.12); }
  .jauge .js i.on { background: var(--bronzeL); }
  .jauge .jg { font: 400 26px/1.2 Inter; color: var(--texte); }

  .escalier { position: relative; }
  .marche { position: absolute; bottom: 0; border-radius: 10px 10px 0 0; padding: 14px 16px; display: flex; flex-direction: column; justify-content: space-between;
    border: 2px solid rgba(248,246,243,.14); border-bottom: none; background: rgba(248,246,243,.03); }
  .marche .num { font: 800 34px/1 Fujecka; color: var(--doux); }
  .marche .nom { font: 600 19px/1.15 Inter; letter-spacing: .1em; text-transform: uppercase; color: var(--doux); }
  .marche.passe { border-color: rgba(179,150,116,.45); }
  .marche.passe .num, .marche.passe .nom { color: rgba(179,150,116,.8); }
  .marche.actif { background: var(--bronzeL); border-color: var(--bronzeL); }
  .marche.actif .num, .marche.actif .nom { color: var(--noir); }
  .marche.neutre { border-color: rgba(179,150,116,.6); }
  .marche.neutre .num { color: var(--bronzeL); }
  .marche.neutre .nom { color: var(--creme); }

  .budget { display: flex; height: 150px; border-radius: 14px; overflow: hidden; }
  .budget > div { display: flex; align-items: flex-end; padding: 18px 22px; font: 600 21px/1 Inter; letter-spacing: .16em; text-transform: uppercase; }
  .budget .b1 { flex: 7; background: rgba(248,246,243,.10); color: var(--doux); }
  .budget .b2 { flex: 3; color: var(--noir);
    background: repeating-linear-gradient(-45deg, var(--bronzeL) 0 14px, #9d8263 14px 28px); }
  .fleche { position: absolute; top: 170px; display: flex; align-items: flex-start; gap: 6px; }
  .fleche svg { width: 120px; height: 90px; margin-top: -30px; order: 2; }
  .fleche svg path { fill: none; stroke: var(--bronzeL); stroke-width: 4; stroke-linecap: round; stroke-linejoin: round; }

  .liste .item { display: flex; align-items: baseline; gap: 30px; padding: 22px 0; border-bottom: 2px solid rgba(248,246,243,.1); font: 400 40px/1.2 Inter; color: var(--creme); }
  .liste .item:first-child { border-top: 2px solid rgba(248,246,243,.1); }
  .liste .item span { font: 800 40px/1 Fujecka; color: var(--bronzeL); width: 70px; }

  .guillemet { position: absolute; left: 70px; top: 150px; z-index: 2; font: 700 260px/1 Georgia, serif; color: rgba(179,150,116,.45); }
  .cit { font-family: Fujecka; font-weight: 800; line-height: 1.04; text-transform: uppercase; color: var(--creme); }

  .signet { position: absolute; left: 80px; top: 160px; width: 64px; height: 80px; z-index: 3; }
  .signet path { fill: none; stroke: var(--bronzeL); stroke-width: 5; stroke-linejoin: round; }
  .bouton { background: var(--bronzeL); color: var(--noir); border-radius: 16px; height: 128px; display: grid; place-items: center;
    font: 800 40px/1 Fujecka; letter-spacing: .03em; text-transform: uppercase; }
  .rassure { margin-top: 22px; text-align: center; font: 400 25px/1 Inter; color: var(--doux); letter-spacing: .04em; }
</style>`);

// =====================================================================================
// Gabarits « en flux » pour les carrousels suivants : le contenu s'empile de haut en bas,
// plus besoin de positionner chaque bloc à la main.
// =====================================================================================

const ICONES = { plus: '+', moins: '−', check: '✓', croix: '✕', alerte: '!' };

const VISUELS = {
  // Liste à puces avec icône ronde
  puces: (items, icone = 'check') => `<div class="puces">${items.map((t, i) =>
    `<div><b class="ic ${icone}">${icone === 'num' ? i + 1 : ICONES[icone]}</b><span>${t}</span></div>`).join('')}</div>`,
  // Pastilles
  chips: (items) => `<div class="chips">${items.map((t) => `<span>${t}</span>`).join('')}</div>`,
  // Frise d'étapes
  etapes: (items) => `<div class="etapes">${items.map((t, i) => `<div><i></i><span>${t}</span></div>`).join('')}</div>`,
  // Deux cartes côte à côte : [{tag, titre, texte, on}]
  duel: (cartes) => `<div class="duel">${cartes.map((c) =>
    `<div class="${c.on ? 'on' : ''}${c.off ? ' off' : ''}"><em>${c.tag}</em><strong>${c.titre}</strong>${c.texte ? `<p>${c.texte}</p>` : ''}</div>`).join('')}</div>`,
  // 12 mois bloqués
  mois: (legende) => `<div class="mois">${'JFMAMJJASOND'.split('').map((m) => `<div><i></i><span>${m}</span></div>`).join('')}</div><div class="legende">${legende}</div>`,
  // Vignettes photo avec légende
  vignettes: (items) => `<div class="vignettes">${items.map(([src, t]) => `<figure><img src="${src}"><figcaption>${t}</figcaption></figure>`).join('')}</div>`,
  // Équation en cases
  equation: (cases) => `<div class="equation">${cases.map((c) => c === '=' || c === '+' ? `<b>${c}</b>` : `<span>${c}</span>`).join('')}</div>`,
  // Comparaison de barres (hauteurs relatives, sans chiffres)
  barres: (groupes) => `<div class="barres">${groupes.map((g) => `<div class="g"><div class="pile">${g.segments.map((h) =>
    `<i style="height:${h}px" class="${g.on ? 'on' : ''}"></i>`).join('')}</div><span>${g.label}</span></div>`).join('')}</div>`,
  // Cycle de l'argent
  cycle: (labels) => `<div class="cycle"><svg viewBox="0 0 300 300"><defs><marker id="fl" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="22" markerHeight="22" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#B39674"/></marker></defs>
    <path d="M150 30 A120 120 0 0 1 254 210"/><path d="M234 236 A120 120 0 0 1 66 236"/><path d="M46 210 A120 120 0 0 1 130 32"/></svg>
    ${labels.map((l, i) => `<span class="c${i}">${l}</span>`).join('')}</div>`,
  // Deux colonnes opposées
  colonnes: (cols) => `<div class="colonnes">${cols.map(([h, t]) => `<div><em>${h}</em><p>${t}</p></div>`).join('')}</div>`,
};

function flux(s) {
  const parts = [];
  if (s.surTitre) parts.push(`<div class="sur-titre">${s.surTitre}</div>`);
  if (s.titre) parts.push(`<div class="titre" style="font-size:${s.taille || 80}px">${s.titre}</div>`);
  if (s.visuelAvant) parts.push(s.visuelAvant);
  if (s.corps) parts.push(`<div class="corps">${paras(s.corps)}</div>`);
  if (s.visuel) parts.push(s.visuel);
  if (s.main) parts.push(note(0, s.main, s.nom).replace(' style="top:0px"', '').replace('class="bloc note"', 'class="note"'));
  return parts.join('');
}

Object.assign(GABARITS, {
  // Slide de texte en flux, avec bandeau photo, grand numéro ou personnage détouré en option
  page(C, s, n) {
    const H = s.bande || 0;
    const fond = (H ? `<div class="bande" style="height:${H}px;background-image:url(${s.photo});${s.photoStyle || ''}"></div>` : '')
      + (s.decoupe ? `<img class="decoupe" src="${s.decoupe}" style="${s.decoupeStyle || ''}">` : '');
    if (H && s.kick && !s.surTitre) s = { ...s, surTitre: s.kick };
    const num = s.num && !H ? `<div class="grand-num">${s.num}</div>` : '';
    return cadre(C, n, `${num}<div class="flux ${s.centre !== false && !H ? 'centre' : ''}" style="top:${H ? H - 40 : 175}px;${s.fluxStyle || ''}">${flux(s)}</div>`,
      { kick: H ? null : s.kick, fond, classe: H ? 'avec-bande' : '' });
  },

  // Couverture en flux : photo plein cadre ou personnage détouré, signature de Guillaume
  une(C, s, n) {
    const fond = (s.photo ? `<div class="photo" style="background-image:url(${s.photo});${s.photoStyle || ''}"></div><div class="voile" style="${s.voile || ''}"></div>` : '')
      + (s.decoupe ? `<img class="decoupe" src="${s.decoupe}" style="${s.decoupeStyle || ''}">` : '') + (s.surPhoto || '');
    return cadre(C, n, `<div class="auteur"><img src="${AVA}" alt=""><div><b>Guillaume Herbin</b><span>${s.auteur || "16 ans dans l'achat-revente auto"}</span></div></div>
      <div class="flux bas" style="${s.fluxStyle || ''}">${s.visuel || ''}<div class="titre" style="font-size:${s.taille || 96}px">${s.titre}</div>${s.sous ? `<div class="corps" style="font-size:32px;${s.sousStyle || ''}">${paras(s.sous)}</div>` : ''}</div>`,
    { fond, sansProg: true, classe: 'couv' });
  },

  // Fin : enregistrer, question signée, bouton du test
  fin(C, s, n) {
    return cadre(C, n, `<div class="flux" style="top:170px;bottom:150px;justify-content:space-between">
      <div style="display:flex;flex-direction:column;gap:34px">
        <svg class="signet2" viewBox="0 0 64 80"><path d="M6 4 H58 V76 L32 56 L6 76 Z"/></svg>
        <div class="titre" style="font-size:${s.taille || 100}px">${s.titre}</div>
        <div class="corps">${paras(s.corps)}</div>
        ${note(0, s.main, 'Guillaume Herbin').replace(' style="top:0px"', '').replace('class="bloc note"', 'class="note"')}
        ${s.visuel || ''}
      </div>
      <div><div class="bouton">Teste ton profil d’entrepreneur</div><div class="rassure">13 questions • 3 minutes • Résultat immédiat</div></div>
    </div>`, { kick: s.kick || 'Avant de partir', classe: 'fin' });
  },
});

document.head.insertAdjacentHTML('beforeend', `<style>
  .flux { position: absolute; left: 80px; right: 80px; bottom: 150px; z-index: 3; display: flex; flex-direction: column; gap: 46px; }
  .flux .corps { font-size: 40px; }
  .flux .main { font-size: 58px; }
  .flux.centre { justify-content: center; }
  .flux.bas { top: auto; bottom: 150px; gap: 30px; }
  .flux .note { position: static; }
  .sur-titre { font: 600 24px/1 Inter; letter-spacing: .22em; text-transform: uppercase; color: var(--bronzeL); margin-bottom: -22px; }
  .bande { position: absolute; left: 0; right: 0; top: 0; z-index: 1; background-size: cover; background-position: center;
    -webkit-mask-image: linear-gradient(180deg, #000 0%, #000 62%, transparent 100%); mask-image: linear-gradient(180deg, #000 0%, #000 62%, transparent 100%); }
  .avec-bande .prog { z-index: 6; }
  .decoupe { position: absolute; z-index: 1; bottom: 0; }
  .pied { z-index: 6; }
  .signet2 { width: 52px; height: 66px; }
  .signet2 path { fill: none; stroke: var(--bronzeL); stroke-width: 5; stroke-linejoin: round; }

  .puces { display: flex; flex-direction: column; gap: 24px; }
  .puces > div { display: flex; align-items: center; gap: 26px; font: 400 42px/1.25 Inter; color: var(--creme); }
  .puces .ic { flex: none; width: 58px; height: 58px; border-radius: 50%; display: grid; place-items: center; font: 600 28px/1 Inter;
    border: 2px solid var(--bronzeL); color: var(--bronzeL); }
  .puces .ic.check { background: var(--bronzeL); color: var(--noir); }
  .puces .ic.croix { border-color: rgba(248,246,243,.35); color: rgba(248,246,243,.7); }
  .puces .ic.num { font-family: Fujecka; font-weight: 800; }
  .puces strong { font-weight: 600; color: var(--creme); }

  .chips { display: flex; flex-wrap: wrap; gap: 16px; }
  .chips span { padding: 20px 30px; border-radius: 44px; border: 2px solid var(--bronzeL); font: 600 34px/1 Inter; color: var(--creme); }

  .etapes { display: flex; justify-content: space-between; position: relative; padding-top: 6px; }
  .etapes::before { content: ""; position: absolute; left: 20px; right: 20px; top: 26px; height: 3px; background: rgba(179,150,116,.45); }
  .etapes > div { position: relative; width: 25%; display: flex; flex-direction: column; align-items: flex-start; gap: 18px; }
  .etapes i { width: 42px; height: 42px; border-radius: 50%; background: var(--noir); border: 3px solid var(--bronzeL); }
  .etapes > div:last-child i { background: var(--bronzeL); }
  .etapes span { font: 600 30px/1.2 Inter; color: var(--creme); padding-right: 10px; }

  .duel { display: flex; gap: 20px; }
  .duel > div { flex: 1; border: 2px solid rgba(248,246,243,.16); border-radius: 18px; padding: 30px; background: rgba(248,246,243,.03); }
  .duel > div.on { border-color: var(--bronzeL); background: rgba(179,150,116,.12); }
  .duel > div.off { opacity: .45; }
  .duel em { display: block; font: 600 20px/1 Inter; letter-spacing: .18em; text-transform: uppercase; color: var(--bronzeL); font-style: normal; margin-bottom: 16px; }
  .duel strong { display: block; font: 800 44px/1.05 Fujecka; text-transform: uppercase; color: var(--creme); }
  .duel p { margin-top: 14px; font: 400 27px/1.3 Inter; color: var(--texte); }

  .mois { display: grid; grid-template-columns: repeat(12, 1fr); gap: 8px; }
  .mois div { display: flex; flex-direction: column; align-items: center; gap: 10px; }
  .mois i { width: 100%; height: 110px; border-radius: 8px; background: repeating-linear-gradient(-45deg, var(--bronzeL) 0 10px, #9d8263 10px 20px); }
  .mois div:last-child i { background: rgba(248,246,243,.12); }
  .mois span { font: 600 22px/1 Inter; color: var(--doux); }
  .legende { margin-top: 14px; font: 600 22px/1 Inter; letter-spacing: .16em; text-transform: uppercase; color: var(--doux); }

  .vignettes { display: flex; gap: 18px; }
  .vignettes figure { flex: 1; }
  .vignettes img { width: 100%; height: 200px; object-fit: cover; border-radius: 14px; display: block; }
  .vignettes figcaption { margin-top: 12px; font: 600 21px/1.2 Inter; letter-spacing: .12em; text-transform: uppercase; color: var(--doux); }

  .equation { display: flex; align-items: center; gap: 16px; }
  .equation span { flex: 1; min-height: 150px; border: 2px solid rgba(179,150,116,.6); border-radius: 16px; display: grid; place-items: center; text-align: center;
    padding: 16px; font: 800 34px/1.05 Fujecka; text-transform: uppercase; color: var(--creme); }
  .equation span:first-child { background: rgba(179,150,116,.14); }
  .equation b { font: 800 50px/1 Fujecka; color: var(--bronzeL); }

  .barres { display: flex; gap: 60px; align-items: flex-end; height: 330px; }
  .barres .g { display: flex; flex-direction: column; align-items: flex-start; gap: 16px; }
  .barres .pile { display: flex; gap: 10px; align-items: flex-end; }
  .barres i { width: 110px; border-radius: 10px 10px 0 0; background: rgba(248,246,243,.18); }
  .barres i.on { background: var(--bronzeL); }
  .barres span { font: 600 22px/1.25 Inter; letter-spacing: .1em; text-transform: uppercase; color: var(--doux); max-width: 380px; }

  .cycle { position: relative; width: 420px; height: 420px; margin: 0 auto; }
  .cycle svg { width: 420px; height: 420px; }
  .cycle path { fill: none; stroke: var(--bronzeL); stroke-width: 6; stroke-linecap: round; }
  .cycle span { position: absolute; font: 800 32px/1 Fujecka; text-transform: uppercase; color: var(--creme); white-space: nowrap; transform: translate(-50%, -50%); }
  .cycle .c0 { left: 210px; top: 18px; } .cycle .c1 { left: 400px; top: 330px; } .cycle .c2 { left: 20px; top: 330px; }

  .colonnes { display: flex; gap: 20px; }
  .colonnes > div { flex: 1; padding: 30px; border-radius: 18px; border: 2px solid rgba(248,246,243,.16); }
  .colonnes > div:last-child { border-color: var(--bronzeL); }
  .colonnes em { display: block; font: 600 20px/1.2 Inter; letter-spacing: .16em; text-transform: uppercase; color: var(--bronzeL); font-style: normal; margin-bottom: 16px; }
  .colonnes p { font: 400 33px/1.3 Inter; color: var(--creme); }
  .colonnes strong { font-weight: 600; color: var(--bronzeL); }
</style>`);
