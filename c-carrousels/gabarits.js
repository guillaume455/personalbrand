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
