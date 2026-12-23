/*
 * Gabarit FORGE « Devine la marge » : les briques du format et les 12 plans, pilotés par window.EP (données de l'épisode).
 * À réutiliser tel quel pour les épisodes suivants : seule la page reel.html change (photos, chiffres, accroches, mots clés).
 *
 * Briques : heroPhoto (photo en plein cadre, bords fondus sur un fond flouté), framedPhoto (vignette encadrée, 900 px max),
 * priceTag (étiquette de prix), dayGrid (jours qui se remplissent + tampon), countdown (3, 2, 1 pendant le silence),
 * calcRow (calcul posé ligne par ligne), compareCols (deux colonnes).
 *
 * Le texte de la voix suit toujours le même squelette (une ligne de script.txt par rôle) :
 *   0 intro (fiche technique)  1 neuf  2 achat  3 vendu  4 devine (+ silence 3, 2, 1)  5 révélation  6 écart  7 révision et marge
 *   8 « pas quand on débute »  9 ce qu'il faut (métier, réseau)  10 l'argent à immobiliser  11 appel à l'action (écran de fin)
 * pInterm (deux colonnes achat-revente / intermédiation) reste disponible pour un épisode qui en parle.
 * Épisode 2 (Jeep) : squelette « l'écart n'est pas la marge » (pAchat, pEtat, pEcart, pCalcTva, pSortis, pSansAchat, voir plus bas).
 * EP.ph nomme les photos de chaque rôle (hero, neuf, achat, devine) ; EP.clip anime une vignette à partir d'images extraites d'une vidéo.
 * EP.re donne, par ligne, les mots qui déclenchent les animations (expressions régulières sur les mots de timings.json).
 */
const EP = window.EP;

// ---------- photo en plein cadre : fond flouté + premier plan aux bords fondus (photos plus petites que l'écran) ----------
const HOFF = document.createElement('canvas'); HOFF.width = W; HOFF.height = H; const hctx = HOFF.getContext('2d');
function heroPhoto(name, z, fx, fy, cy = 900, o = {}) { const im = PH[name]; if (!im) return;
  const s = Math.max(W / im.width, H / im.height) * 1.1, bw = im.width * s, bh = im.height * s;
  ctx.save(); ctx.filter = 'blur(30px) brightness(0.55) saturate(0.9)'; ctx.drawImage(im, clamp(W / 2 - bw * fx, W - bw, 0), clamp(H / 2 - bh * fy, H - bh, 0), bw, bh); ctx.restore();
  const dw = W * z, dh = dw * im.height / im.width, dx = clamp(W / 2 - dw * fx, W - dw, 0), dy = cy - dh * fy;
  hctx.globalCompositeOperation = 'source-over'; hctx.clearRect(0, 0, W, H); hctx.filter = o.filter || 'contrast(1.05) saturate(1.04) brightness(1.08)';
  hctx.drawImage(im, dx, dy, dw, dh); hctx.filter = 'none';
  const m = hctx.createLinearGradient(0, dy, 0, dy + dh), e = 170 / dh;
  m.addColorStop(0, 'rgba(0,0,0,0)'); m.addColorStop(e, 'rgba(0,0,0,1)'); m.addColorStop(1 - e, 'rgba(0,0,0,1)'); m.addColorStop(1, 'rgba(0,0,0,0)');
  hctx.globalCompositeOperation = 'destination-in'; hctx.fillStyle = m; hctx.fillRect(0, 0, W, H); hctx.globalCompositeOperation = 'source-over';
  ctx.drawImage(HOFF, 0, 0); if (o.dark) { ctx.fillStyle = `rgba(10,10,10,${o.dark})`; ctx.fillRect(0, 0, W, H); } vignette(o.vig === undefined ? 0.35 : o.vig); }

// ---------- vignette encadrée : la photo ne dépasse jamais 900 px de large à l'écran ----------
function framedPhoto(name, cx, cy, w, t, t0, o = {}) { const im = PH[name]; if (!im || t < t0) return; w = Math.min(w, 900);
  const h = w * im.height / im.width, p = popIn(t, t0, 0.4), rot = (o.rot === undefined ? -0.02 : o.rot) * (1 - eOut(prog(t, t0, 0.6)));
  const zin = 1 + 0.06 * eIO(prog(t, t0, o.kb || 4));   // zoom lent à l'intérieur du cadre (la taille affichée reste ≤ 900 px)
  ctx.save(); ctx.globalAlpha *= p.a; ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(p.k, p.k);
  ctx.shadowColor = 'rgba(0,0,0,.7)'; ctx.shadowBlur = 60; ctx.shadowOffsetY = 18; ctx.fillStyle = '#100E0B'; rrect(-w / 2 - 18, -h / 2 - 18, w + 36, h + 36, 22); ctx.fill(); ctx.shadowColor = 'transparent';
  ctx.save(); rrect(-w / 2, -h / 2, w, h, 10); ctx.clip(); ctx.filter = 'contrast(1.05) saturate(1.02)'; const dw = w * zin, dh = h * zin;
  ctx.drawImage(im, -dw / 2 + (o.px || 0) * (zin - 1) * w, -dh / 2, dw, dh); ctx.filter = 'none';
  if (o.dark) { ctx.fillStyle = `rgba(10,10,10,${o.dark})`; ctx.fillRect(-w / 2, -h / 2, w, h); } ctx.restore();
  ls(C.bronze, 4); rrect(-w / 2 - 18, -h / 2 - 18, w + 36, h + 36, 22); ctx.stroke(); ls('rgba(248,246,243,.25)', 2); rrect(-w / 2, -h / 2, w, h, 10); ctx.stroke(); ctx.restore(); }

// ---------- étiquette de prix (forme d'étiquette à œillet, crème, filet bronze) ----------
function tagShape(w, h) { const n = h * 0.32; ctx.beginPath(); ctx.moveTo(-w / 2 + n, -h / 2); ctx.lineTo(w / 2 - 18, -h / 2); ctx.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + 18);
  ctx.lineTo(w / 2, h / 2 - 18); ctx.quadraticCurveTo(w / 2, h / 2, w / 2 - 18, h / 2); ctx.lineTo(-w / 2 + n, h / 2); ctx.lineTo(-w / 2, 0); ctx.closePath(); }
function priceTag(label, value, x, y, t, t0, o = {}) { if (t < t0) return; const w = o.w || 820, h = o.h || 250, size = o.size || 140;
  const p = prog(t, t0, 0.45), k = o.drop === false ? popIn(t, t0).k : 1.55 - 0.55 * back(p), swing = (o.rot === undefined ? -0.035 : o.rot) + 0.06 * Math.sin((t - t0) * 9) * Math.exp(-(t - t0) * 4) * (o.drop === false ? 0 : 1);
  ctx.save(); ctx.globalAlpha *= clamp(p * 5); ctx.translate(x, y); ctx.rotate(swing); ctx.scale(k * (o.k || 1), k * (o.k || 1));
  ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 14; ctx.fillStyle = o.bg || C.cream; tagShape(w, h); ctx.fill(); ctx.shadowColor = 'transparent';
  ls(C.bronze, 6); tagShape(w - 22, h - 22); ctx.stroke(); ctx.fillStyle = C.bg; ctx.beginPath(); ctx.arc(-w / 2 + h * 0.3, 0, 16, 0, 7); ctx.fill();
  const tx = h * 0.18; text(label, tx, -h / 2 + 70, 44, { color: C.bronze, track: 3 });
  F(800, size); const vw = ctx.measureText(value).width, vs = vw > w - h * 0.6 ? size * (w - h * 0.6) / vw : size;
  text(value, tx, h / 2 - 42, vs, { color: o.valCol || C.ink }); ctx.restore(); }

// ---------- jours qui se remplissent (3 semaines = 21 cases), tampon à la fin ----------
function dayGrid(n, t, t0, t1, y0 = 560) { const cols = 7, cell = 112, gap = 16, x0 = W / 2 - (cols * cell + (cols - 1) * gap) / 2, rows = Math.ceil(n / cols);
  const filled = n * eIO(prog(t, t0, Math.max(0.6, t1 - t0)));
  for (let k = 0; k < n; k++) { const c = k % cols, r = Math.floor(k / cols), x = x0 + c * (cell + gap), y = y0 + r * (cell + gap), f = clamp(filled - k);
    ctx.fillStyle = 'rgba(248,246,243,.05)'; rrect(x, y, cell, cell, 14); ctx.fill(); ls(C.line, 3); ctx.stroke();
    if (f > 0) { ctx.save(); ctx.globalAlpha = f; scaled(x + cell / 2, y + cell / 2, 0.7 + 0.3 * eOut(f), () => { ctx.fillStyle = C.bronze; rrect(x, y, cell, cell, 14); ctx.fill(); }); ctx.restore(); }
    text(String(k + 1), x + cell / 2, y + cell / 2 + 16, 44, { color: f > 0.5 ? C.cream : C.muted }); }
  return { y1: y0 + rows * (cell + gap) - gap, filled }; }

// ---------- compte à rebours 3, 2, 1 pendant le silence (un son par chiffre, voir build-mix.py) ----------
const CD = () => S0(5) - 3.1;   // les trois chiffres tiennent dans les 3,1 s qui précèdent la révélation
function countdown(t, cx = W / 2, cy = 900) { const c0 = CD(); if (t < c0 || t >= S0(5) - 0.05) return;
  const k = Math.min(2, Math.floor((t - c0) / 1.0)), d = (t - c0) - k, p = prog(d, 0, 0.25);
  ctx.fillStyle = `rgba(10,10,10,${0.5 * clamp((t - c0) / 0.2)})`; ctx.fillRect(0, 0, W, H);
  ls('rgba(248,246,243,.15)', 18); ctx.beginPath(); ctx.arc(cx, cy, 330, 0, 7); ctx.stroke();
  ls(C.bronzeL, 18); ctx.beginPath(); ctx.arc(cx, cy, 330, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (1 - clamp(d / 1.0)), false); ctx.stroke();
  scaled(cx, cy, 1.5 - 0.5 * back(p), () => text(String(3 - k), cx, cy + 210, 600, { color: C.cream, shadow: SH, a: clamp(p * 4) * (d > 0.85 ? 1 - prog(d, 0.85, 0.15) : 1) })); }

// ---------- calcul posé ligne par ligne (libellé à gauche, montant aligné à droite) ----------
function calcRow(label, value, y, t, t0, o = {}) { if (t < t0) return; const p = eOut(prog(t, t0, 0.3)), dx = (1 - p) * 60, size = o.size || 84;
  ctx.save(); ctx.globalAlpha *= p; text(label, 150 - dx, y, o.lsize || 46, { align: 'left', color: o.lcol || C.muted, track: 2 });
  text(value, 930 + dx, y, size, { align: 'right', color: o.col || C.cream, shadow: SH }); ctx.restore(); }
function calcLine(y, t, t0) { if (t < t0) return; const q = eIO(prog(t, t0, 0.35)); ctx.fillStyle = C.bronze; ctx.fillRect(930 - 780 * q, y, 780 * q, 5); }
function rollNum(from, to, t, t0, d = 0.7) { return t < t0 ? from : from + (to - from) * eOut(prog(t, t0, d)); }

// ---------- deux colonnes : avec achat / sans achat ----------
function compareCol(x, w, t, t0, rows, o = {}) { if (t < t0) return; const p = popIn(t, t0, 0.35), y0 = 470, h = 820;
  ctx.save(); ctx.globalAlpha *= p.a; scaled(x + w / 2, y0 + h / 2, p.k, () => {
    if (o.hot) glow(x + w / 2, y0 + h / 2, 520, '139,115,85', 0.28);
    ctx.fillStyle = o.hot ? 'rgba(139,115,85,.16)' : 'rgba(248,246,243,.04)'; rrect(x, y0, w, h, 28); ctx.fill(); ls(o.hot ? C.bronzeL : C.line, o.hot ? 5 : 3); rrect(x, y0, w, h, 28); ctx.stroke();
    rows.forEach(([str, y, size, col, tk]) => { if (tk !== undefined && t < tk) return; const q = tk === undefined ? popIn(t, t0) : popIn(t, tk);
      ctx.save(); ctx.globalAlpha *= q.a; F(800, size); const sw = ctx.measureText(str).width, s2 = sw > w - 50 ? size * (w - 50) / sw : size;
      scaled(x + w / 2, y0 + y, q.k, () => text(str, x + w / 2, y0 + y, s2, { color: col, shadow: SH })); ctx.restore(); }); }); ctx.restore(); }

// ======================= les plans =======================
const PHN = (role) => (EP.ph || {})[role] || { hero: 'nuit', neuf: 'jour', devine: 'interieur' }[role];
const re = (s, k) => EP.re[s][k];
const ts = (s, k) => at(s, re(s, k));

// 0 : la vraie voiture, zoom lent vers l'avant, fiche technique mot par mot
function pIntro(t) { const p = prog(t, 0, S1(0) + 0.3), q = 0.55 * p + 0.45 * eIO(p), H0 = EP.hero;
  heroPhoto(PHN('hero'), H0.z0 + (H0.z1 - H0.z0) * q, H0.fx0 + (H0.fx1 - H0.fx0) * q, H0.fy, 880); sweep(t, 0.15, 'rgba(248,246,243,0.10)');
  EP.specs.forEach((str, k) => chip(str, [215, 540, 865][k], 1370, t, ts(0, k), { size: 44 })); }

// 1 et 2 : la vignette de jour, le prix neuf, puis l'étiquette d'achat
function pNeuf(t) { bgBase(t); const a = A(1), tb = A(2), mv = eIO(prog(t, tb, 0.45));
  framedPhoto(PHN('neuf'), W / 2, 760, 900, t, a, { kb: 6 });
  const y1 = 1235 - 900 * mv, y2 = 1400 - 990 * mv, s2 = 150 - 76 * mv;
  ctx.save(); ctx.globalAlpha = 1 - 0.4 * mv; tag(EP.neufLabel, t, a + 0.1, y1, 54 - 12 * mv, C.cream, { shadow: SH });
  if (t >= ts(1, 0)) text(eur(rollNum(0, EP.neuf, t, ts(1, 0), 0.9)), W / 2, y2, s2, { color: C.bronzeL, shadow: SH, stroke: 6, strokeColor: 'rgba(0,0,0,.5)' }); ctx.restore();
  priceTag('ACHAT', eur(EP.achat), W / 2, 1330, t, ts(2, 0), { size: 150 }); }

// 3 : trois semaines qui défilent, tampon VENDU
function pVendu(t) { bgBase(t); const a = A(3), tv = ts(3, 0);
  tag(EP.dureeLabel, t, a + 0.05, 440, 76, C.cream, { shadow: SH }); const g = dayGrid(EP.jours, t, a + 0.15, tv - 0.05, 560);
  tag('J+' + Math.round(g.filled), t, a + 0.2, g.y1 + 190, 120, C.bronzeL, { shadow: SH, stroke: 0 });
  stamp('VENDU', W / 2, 760, t, tv, { size: 190, color: C.cream, fill: 'rgba(139,115,85,.92)', rot: -0.12 }); }

// 4 : devine le prix, puis compte à rebours ; 5 : la révélation
function pDevine(t) { bgBase(t); const a = A(4), c0 = CD();
  framedPhoto(PHN('devine'), W / 2, 960, 900, t, a, { kb: 7, dark: t >= c0 ? 0.25 * clamp((t - c0) / 0.3) : 0 });
  const pulse = t < c0 ? 1 + 0.05 * Math.sin((t - a) * 8) : 1; priceTag('PRIX DE VENTE', '?', W / 2, 400, t, a + 0.05, { w: 760, h: 230, size: 150, k: pulse });
  if (t >= S1(4) + 0.2) tag('DEVINE', t, S1(4) + 0.2, 1420, 70, C.bronzeL, { shadow: SH });
  countdown(t, W / 2, 960); }
function pReveal(t) { bgBase(t); const a = A(5), tr = ts(5, 0); framedPhoto(PHN('devine'), W / 2, 960, 900, t, -10, { kb: 7 });
  const v = rollNum(EP.achat, EP.vente, t, tr - 0.02, 0.75), done = t >= tr + 0.75, k = done ? 1 + 0.08 * (1 - eOut(prog(t, tr + 0.75, 0.3))) : 1;
  if (done) glow(W / 2, 400, 520, '179,150,116', 0.35 * (1 - prog(t, tr + 0.75, 1.2)));
  priceTag('PRIX DE VENTE', eur(v), W / 2, 400, t, -10, { w: 760, h: 230, size: 130, k, drop: false, valCol: done ? C.bronze : C.ink });
  tag('ACHAT ' + eur(EP.achat), t, tr + 0.9, 1420, 52, C.muted, { shadow: SH }); }

// 6 et 7 : le calcul, ligne par ligne
function pCalc(t) { bgBase(t); const a = A(6), tr = ts(7, 0), tf = ts(7, 1);
  calcRow('VENTE', eur(EP.vente), 470, t, a - 0.02); calcRow('ACHAT', '\u2212\u202F' + eur(EP.achat), 600, t, a + 0.18);
  calcLine(650, t, a + 0.32); calcRow('ÉCART', eur(EP.vente - EP.achat), 770, t, a + 0.42, { col: C.bronzeL, lcol: C.cream, size: 96 });
  calcRow('RÉVISION', '\u2212\u202F' + eur(EP.frais), 900, t, tr); calcLine(950, t, tr + 0.3);
  if (t >= tf - 0.15) { const v = rollNum(EP.vente - EP.achat, EP.marge, t, tf, 0.55), done = t >= tf + 0.55;
    if (done) glow(W / 2, 1150, 480, '179,150,116', 0.3 * (1 - prog(t, tf + 0.55, 1.2)));
    tag('MARGE', t, tf - 0.15, 1050, 44, C.cream, { shadow: SH, track: 3 }); const k = done ? 1 + 0.07 * (1 - eOut(prog(t, tf + 0.55, 0.3))) : 1;
    scaled(W / 2, 1180, k, () => text(eur(v), W / 2, 1240, 190, { color: C.bronzeL, shadow: SH, stroke: 7, strokeColor: 'rgba(0,0,0,.5)' })); }
  chip(EP.dureeChip, W / 2, 1370, t, ts(7, 2), { size: 46 }); }

// 8 : belle opération, mais ce genre d'affaire ne vient pas à nous quand on débute
function pDebutant(t) { bgBase(t); const a = A(8), tm = ts(8, 0), td = ts(8, 1), mv = eIO(prog(t, tm, 0.5));
  ctx.save(); ctx.globalAlpha = 1 - 0.35 * mv; chip(EP.belle || 'BELLE OPÉRATION', W / 2, 640 - 230 * mv, t, a + 0.05, { size: 52 - 10 * mv });
  text(eur(EP.marge), W / 2, 900 - 260 * mv, 220 - 70 * mv, { color: C.bronzeL, shadow: SH }); ctx.restore();
  stamp(EP.debutStamp, W / 2, 1020, t, td, { size: 74, color: C.cream, fill: 'rgba(139,115,85,.94)', rot: -0.07 }); }

// 9 : ce qu'il faut pour la faire (photo de nuit assombrie, conditions qui se cochent)
function checkRow(l1, l2, y, t, t0) { if (t < t0) return; const x = slide(t, t0, 0.5);
  ctx.save(); ctx.translate(x, 0); ctx.fillStyle = 'rgba(10,10,10,.72)'; rrect(90, y - 30, 900, 200, 24); ctx.fill(); ls(C.bronze, 4); rrect(90, y - 30, 900, 200, 24); ctx.stroke();
  ls(C.cream, 7); rrect(130, y + 20, 100, 100, 18); ctx.stroke(); const tk = t0 + 0.25; if (t >= tk) { const q = eOut(prog(t, tk, 0.3)); ls(C.bronzeL, 14); ctx.beginPath(); ctx.moveTo(150, y + 72);
    if (q < 0.4) ctx.lineTo(150 + 28 * q / 0.4, y + 72 + 28 * q / 0.4); else { ctx.lineTo(178, y + 100); ctx.lineTo(178 + 46 * (q - 0.4) / 0.6, y + 100 - 70 * (q - 0.4) / 0.6); } ctx.stroke(); }
  text(l1, 270, l2 ? y + 62 : y + 92, 54, { align: 'left', color: C.cream }); if (l2) text(l2, 270, y + 132, 54, { align: 'left', color: C.bronzeL }); ctx.restore(); }
function pMetier(t) { const p = prog(t, A(9), S1(9) - A(9) + 0.4), H0 = EP.hero;
  heroPhoto(PHN('hero'), H0.z1 + 0.15 * eIO(p), H0.fx1 - 0.04 * p, H0.fy, 880, { dark: 0.58, vig: 0.6 });
  tag('IL FAUT', t, A(9) + 0.05, 520, 90, C.cream, { shadow: SH });
  checkRow('PRO RECONNU', 'DEPUIS DES ANNÉES', 680, t, ts(9, 0)); checkRow('UN RÉSEAU', null, 940, t, ts(9, 1)); }

// 10 : l'argent à immobiliser
function pImmo(t) { bgBase(t); const ti = ts(10, 0);
  if (t >= ti) { const p = prog(t, ti, 0.25), k = 2 - eOut(p); glow(W / 2, 950, 600, '139,115,85', 0.3);
    ctx.save(); ctx.globalAlpha = clamp(p * 5); scaled(W / 2, 930, k, () => text(eur(EP.achat), W / 2, 1000, 210, { color: C.cream, shadow: SH, stroke: 7, strokeColor: 'rgba(0,0,0,.5)' })); ctx.restore();
    tag('IMMOBILISÉS', t, ti + 0.2, 1170, 120, C.bronzeL, { shadow: SH }); }
  chip(EP.dureeImmo, W / 2, 1330, t, ts(10, 1), { size: 46 }); }

// 11 : avec FORGE, l'intermédiation automobile
function pInterm(t) { bgBase(t); const a = A(11), tf = ts(11, 0), ti = ts(11, 1);
  tag('AVEC FORGE', t, tf, 330, 64, C.bronzeL, { shadow: SH });
  compareCol(60, 465, t, a + 0.02, [['ACHAT-REVENTE', 90, 44, C.muted], [eur(EP.achat), 330, 88, C.cream], ['IMMOBILISÉS', 440, 46, C.muted], ['RISQUE', 620, 44, C.muted], ['POUR TOI', 700, 52, C.cream]]);
  compareCol(555, 465, t, ti, [['INTERMÉDIATION', 90, 44, C.cream], ['0\u202F€', 330, 150, C.bronzeL], ['IMMOBILISÉ', 440, 46, C.cream], ['PAS DE STOCK', 660, 56, C.bronzeL]], { hot: true }); }

// ======================= épisode 2 : « l'écart n'est pas la marge » (TVA sur la marge) =======================
// lignes : 0 intro  1 achat  2 état (rien à refaire)  3 vendu  4 devine  5 révélation  6 écart  7 « sauf que »  8 TVA  9 frais  10 il reste
//          11 l'argent sorti d'abord  12 vendre sans acheter  13 signature (écran de fin)

// vignette animée : images extraites d'une vidéo (EP.clip = {prefix, n, fps}), en aller-retour
function clipName(t, t0) { const c = EP.clip, k = Math.max(0, Math.floor((t - t0) * c.fps)) % (2 * c.n - 2), i = k < c.n ? k : 2 * c.n - 2 - k; return c.prefix + i; }
// ligne cochée compacte : libellé crème, valeur bronze
function checkLine(label, value, y, t, t0) { if (t < t0) return; const x = slide(t, t0, 0.5);
  ctx.save(); ctx.translate(x, 0); ctx.fillStyle = 'rgba(10,10,10,.72)'; rrect(90, y - 62, 900, 124, 22); ctx.fill(); ls(C.bronze, 4); rrect(90, y - 62, 900, 124, 22); ctx.stroke();
  ls(C.cream, 6); rrect(122, y - 36, 72, 72, 14); ctx.stroke(); const tk = t0 + 0.2; if (t >= tk) { const q = eOut(prog(t, tk, 0.3)); ls(C.bronzeL, 11); ctx.beginPath(); ctx.moveTo(137, y);
    if (q < 0.4) ctx.lineTo(137 + 20 * q / 0.4, y + 20 * q / 0.4); else { ctx.lineTo(157, y + 20); ctx.lineTo(157 + 32 * (q - 0.4) / 0.6, y + 20 - 50 * (q - 0.4) / 0.6); } ctx.stroke(); }
  F(800, 46); const lw = ctx.measureText(label).width; text(label, 222, y + 17, 46, { align: 'left', color: C.cream }); text(value, 222 + lw + 22, y + 17, 46, { align: 'left', color: C.bronzeL }); ctx.restore(); }

// 1 : l'étiquette d'achat se pose en grand sur la vignette
function pAchat(t) { bgBase(t); const a = A(1); framedPhoto(PHN('achat'), W / 2, 640, 900, t, a, { kb: 6 });
  priceTag('ACHAT', eur(EP.achat), W / 2, 1240, t, ts(1, 0), { size: 160, w: 880, h: 270 }); }
// 2 : l'état de la voiture (vignette vidéo + trois lignes cochées)
function pEtat(t) { bgBase(t); const a = A(2); framedPhoto(clipName(t, a), W / 2, 560, 640, t, a, { kb: 99, rot: 0.02 });
  EP.etat.forEach(([l, v], k) => checkLine(l, v, 1010 + k * 150, t, ts(2, k))); }
// 6 et 7 : l'écart en très grand, puis « sauf que » : il se fige, tremble (REEL.shake) et se fait barrer
function pEcart(t) { bgBase(t); const te = ts(6, 0), t7 = A(7), tx = ts(7, 0), v = EP.vente - EP.achat;
  if (t >= te) { const p = prog(t, te, 0.3), k = 1.8 - 0.8 * eOut(p), frozen = t >= t7; glow(W / 2, 860, 620, frozen ? '90,90,90' : '179,150,116', 0.3);
    ctx.save(); ctx.globalAlpha = clamp(p * 4) * (frozen ? 1 - 0.35 * prog(t, tx, 0.4) : 1);
    scaled(W / 2, 860, k, () => text('+\u202F' + eur(frozen ? v : rollNum(0, v, t, te, 0.6)), W / 2, 940, 200, { color: C.cream, shadow: SH, stroke: 8, strokeColor: 'rgba(0,0,0,.5)' })); ctx.restore();
    strike(110, 970, 880, t, tx, C.bronzeL); }
  chip(EP.dureeChip, W / 2, 1130, t, ts(6, 1), { size: 50 });
  if (t >= tx + 0.3) tag(EP.pasGagne, t, tx + 0.3, 560, 70, C.bronzeL, { shadow: SH }); }
// 8 à 10 : le calcul, la marge qui descend en compteur
function pCalcTva(t) { bgBase(t); const a = A(8), v0 = EP.vente - EP.achat, tt = ts(8, 0), tf = ts(9, 0), tr = ts(10, 0), v1 = v0 - EP.tva, v2 = v1 - EP.frais;
  calcRow('ÉCART', eur(v0), 470, t, a - 0.02, { col: C.cream, lcol: C.cream, size: 96 });
  calcRow('TVA SUR LA MARGE', '\u2212\u202F' + eur(EP.tva), 610, t, tt, { lsize: 40 }); calcRow(EP.fraisLabel, '\u2212\u202F' + eur(EP.frais), 740, t, tf, { lsize: 40 }); calcLine(800, t, tf + 0.25);
  const v = t < tt ? v0 : t < tf ? rollNum(v0, v1, t, tt, 0.7) : rollNum(v1, v2, t, tf, 0.6), done = t >= tr;
  tag(done ? 'IL RESTE' : 'MARGE', t, a + 0.1, 950, 46, C.cream, { shadow: SH, track: 3 });
  if (done) glow(W / 2, 1100, 480, '179,150,116', 0.32 * (1 - prog(t, tr, 1.4)));
  const k = done ? 1 + 0.08 * (1 - eOut(prog(t, tr, 0.35))) : 1;
  scaled(W / 2, 1080, k, () => text(eur(v), W / 2, 1150, done ? 200 : 170, { color: done ? C.bronzeL : C.cream, shadow: SH, stroke: 7, strokeColor: 'rgba(0,0,0,.5)' })); }
// 11 : pour les gagner, l'argent sorti d'abord
function pSortis(t) { bgBase(t); const a = A(11), tx = ts(11, 0), mv = eIO(prog(t, a, 0.5));
  ctx.save(); ctx.globalAlpha = 1 - 0.45 * mv; text(eur(EP.marge), W / 2, 760 - 300 * mv, 200 - 110 * mv, { color: C.bronzeL, shadow: SH }); ctx.restore();
  if (t >= tx) { const p = prog(t, tx, 0.25), k = 2 - eOut(p); glow(W / 2, 950, 620, '139,115,85', 0.32);
    ctx.save(); ctx.globalAlpha = clamp(p * 5); scaled(W / 2, 930, k, () => text(eur(EP.achat), W / 2, 1010, 220, { color: C.cream, shadow: SH, stroke: 7, strokeColor: 'rgba(0,0,0,.5)' })); ctx.restore();
    tag('SORTIS', t, tx + 0.2, 1170, 120, C.bronzeL, { shadow: SH }); tag("D'ABORD", t, tx + 0.35, 1300, 90, C.cream, { shadow: SH }); } }
// 12 : la même voiture, avec ou sans l'acheter
function pSansAchat(t) { bgBase(t); const a = A(12), tz = ts(12, 1), tr = ts(12, 2);
  compareCol(60, 465, t, a + 0.02, [["EN L'ACHETANT", 90, 44, C.muted], [eur(EP.achat), 330, 88, C.cream], ['SORTIS', 440, 50, C.muted]]);
  compareCol(555, 465, t, ts(12, 0), [["SANS L'ACHETER", 90, 44, C.cream], ['0\u202F€', 330, 150, C.bronzeL, tz], ['SORTI', 440, 50, C.cream, tz], ['ZÉRO RISQUE', 660, 58, C.bronzeL, tr]], { hot: true }); }

window.DLM = { pAchat, pEtat, pEcart, pCalcTva, pSortis, pSansAchat,  pIntro, pNeuf, pVendu, pDevine, pReveal, pCalc, pDebutant, pMetier, pImmo, pInterm };

// 12 (épisode 2) : la somme sortie rétrécit, tampon « pas quand on débute » (EP.re[12] = [débute, immobiliser])
function pPasDebut(t) { bgBase(t); const a = A(12), mv = eIO(prog(t, a, 0.5)), td = ts(12, 0), ti = ts(12, 1);
  ctx.save(); ctx.globalAlpha = 1 - 0.3 * mv; text(eur(EP.achat), W / 2, 1010 - 380 * mv, 220 - 80 * mv, { color: C.cream, shadow: SH, stroke: 7, strokeColor: 'rgba(0,0,0,.5)' });
  text("SORTIS D'ABORD", W / 2, 1170 - 420 * mv, 120 - 64 * mv, { color: C.bronzeL, shadow: SH }); ctx.restore();
  stamp(EP.debutStamp, W / 2, 1010, t, td, { size: 74, color: C.cream, fill: 'rgba(139,115,85,.94)', rot: -0.07 });
  chip('À IMMOBILISER', W / 2, 1260, t, ti, { size: 48 }); }
window.DLM.pPasDebut = pPasDebut;
