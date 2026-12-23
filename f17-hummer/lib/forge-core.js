/*
 * Socle commun des Reels FORGE (repris du Reel AdBlue) : outils de dessin, fonds, grain, photos, sous-titres mot à mot,
 * accroche incrustée, écran de fin et moteur renderAt(t) déterministe.
 * La page définit window.REEL avant de charger ce fichier :
 *   photos {nom: chemin}, scenes [fonction par ligne de script.txt], kicks [[ligne, regex]], subcuts [[ligne, regex]],
 *   cont Set (lignes sans coupe), hideSubs Set, keyw regex (mots en bronze), hooks {A: [[[texte, couleur], ...], ...]},
 *   finLine (ligne qui ouvre l'écran de fin, ou null : écran de fin après la voix), endHold (s), shake (t => [dx, dy]).
 * Charte : #0A0A0A, crème #F8F6F3, bronze #8B7355, Fujecka. Zones libres : 150 px en haut, 250 px en bas (interface Instagram).
 */
const W = 1080, H = 1920;
const C = { bg: '#0A0A0A', cream: '#F8F6F3', bronze: '#8B7355', bronzeL: '#B39674', bronzeD: '#5E4D39', ink: '#0A0A0A',
  muted: 'rgba(248,246,243,0.55)', panel: '#15130F', panel2: '#1E1B17', line: '#2C2823' };
const R = window.REEL;
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
const HOOK = new URLSearchParams(location.search).get('hook');
let T = null, WORDS = [], VEND = 0, DUR = 0;
const logoFull = new Image(); logoFull.src = 'assets/logo/forge-entete-fond-sombre.svg';
const PH = {};
const ff = (w, f) => new FontFace('Fujecka', `url(assets/fonts/${f})`, { weight: String(w) });
window.ready = Promise.all([
  fetch('timings.json').then((r) => r.json()).then((j) => { T = j; WORDS = j.words; VEND = j.voice_end; DUR = VEND + (R.endHold || 2); window.DURATION = DUR; }),
  ...[ff(700, 'FUJECKA-Bold.ttf'), ff(800, 'FUJECKA-ExtraBold.ttf')].map((f) => f.load().then((x) => document.fonts.add(x))),
  new Promise((r) => { logoFull.onload = r; logoFull.onerror = r; }),
  ...Object.entries(R.photos).map(([n, src]) => new Promise((r) => { const i = new Image(); i.onload = () => { PH[n] = i; r(); }; i.onerror = r; i.src = src; })),
]);

// ---------- outils ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, a, d) => clamp((t - a) / d);
const eOut = (x) => 1 - Math.pow(1 - clamp(x), 3);
const eIO = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const eIn = (x) => Math.pow(clamp(x), 2.2);
const back = (x) => { x = clamp(x); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const rnd = (k) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
function wd(s, k) { const l = WORDS.filter((w) => w.s === s); return l[k < 0 ? l.length + k : k]; }
function wf(s, re) { return WORDS.find((w) => w.s === s && re.test(w.w)); }
const wt = (s, re, k = 0) => (wf(s, re) || wd(s, k)).start;
const S0 = (s) => wd(s, 0).start, S1 = (s) => wd(s, -1).end;
function F(w, s) { ctx.font = `${w} ${s}px Fujecka`; }
function text(str, x, y, size, o = {}) {
  ctx.save(); F(o.w || 800, size); ctx.textAlign = o.align || 'center'; ctx.textBaseline = 'alphabetic';
  ctx.globalAlpha *= o.a === undefined ? 1 : o.a; ctx.fillStyle = o.color || C.cream;
  if (o.track) ctx.letterSpacing = o.track + 'px';
  if (o.shadow) { ctx.shadowColor = o.shadow; ctx.shadowBlur = 28; ctx.shadowOffsetY = 6; }
  if (o.stroke) { ctx.lineJoin = 'round'; ctx.strokeStyle = o.strokeColor || '#000'; ctx.lineWidth = o.stroke; ctx.strokeText(str, x, y); }
  ctx.fillText(str, x, y); ctx.restore();
}
function popIn(t, t0, d = 0.3) { return { a: clamp((t - t0) / 0.08), k: 0.84 + 0.16 * back(prog(t, t0, d)) }; }
function scaled(x, y, k, fn) { ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.translate(-x, -y); fn(); ctx.restore(); }
function rrect(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function ls(col = C.cream, lw = 7) { ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; }
function tag(str, t, t0, y, size, col, o = {}) { if (t < t0) return; const p = popIn(t, t0); if (!o.stroke) o = { stroke: Math.max(5, size * 0.06), strokeColor: 'rgba(0,0,0,.6)', ...o }; ctx.save(); ctx.globalAlpha *= p.a; scaled(W / 2, y, p.k, () => text(str, o.x || W / 2, y, size, { color: col, ...o })); ctx.restore(); }
function chip(str, x, y, t, t0, o = {}) { // étiquette pilule (crème, texte encre, filet bronze)
  if (t < t0) return; const p = popIn(t, t0); F(800, o.size || 50); const w = ctx.measureText(str).width + 70, h = (o.size || 50) * 1.6;
  ctx.save(); ctx.globalAlpha *= p.a; scaled(x, y, p.k, () => { ctx.shadowColor = 'rgba(0,0,0,.45)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 8;
    ctx.fillStyle = o.bg || C.cream; rrect(x - w / 2, y - h / 2, w, h, h / 2); ctx.fill(); ctx.shadowColor = 'transparent';
    ls(o.border || C.bronze, 4); ctx.stroke(); text(str, x, y + (o.size || 50) * 0.36, o.size || 50, { color: o.color || C.ink }); }); ctx.restore(); }

// ---------- textures et fonds ----------
const GRAIN = []; for (let k = 0; k < 6; k++) { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); const d = g.createImageData(256, 256);
  for (let i = 0; i < d.data.length; i += 4) { const v = Math.random() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); GRAIN.push(c); }
function grain(t, a = 0.07) { ctx.save(); ctx.globalAlpha = a; ctx.globalCompositeOperation = 'overlay'; const g = GRAIN[Math.floor(t * 24) % 6];
  for (let x = 0; x < W; x += 256) for (let y = 0; y < H; y += 256) ctx.drawImage(g, x, y); ctx.restore(); }
function vignette(a = 0.65) { const g = ctx.createRadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.5, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${a})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
function glow(x, y, r, rgb, a) { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); }
function bgDark(t, gx = W / 2, gy = 900) {
  ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H);
  glow(gx + Math.sin(t * 0.4) * 60, gy, 900, '139,115,85', 0.22); glow(W * 0.9, 200, 600, '139,115,85', 0.08);
  ctx.save(); ctx.strokeStyle = 'rgba(248,246,243,0.035)'; ctx.lineWidth = 2; const off = (t * 12) % 72;
  for (let x = -72 + off; x < W; x += 72) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
  for (let y = -72 + off; y < H; y += 72) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); } ctx.restore();
  dust(t, 'rgba(196,168,130,'); }
function bgCream(t) { ctx.fillStyle = C.cream; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = 'rgba(139,115,85,0.10)'; ctx.beginPath(); ctx.arc(-60 + Math.sin(t * 0.5) * 30, 380, 330, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.arc(W + 40, 1500 + Math.cos(t * 0.4) * 30, 380, 0, 7); ctx.fill();
  ctx.fillStyle = 'rgba(139,115,85,0.06)'; ctx.beginPath(); ctx.arc(W * 0.8, 260, 160, 0, 7); ctx.fill(); }
function bgBronze(t) { const g = ctx.createLinearGradient(0, 0, W, H); g.addColorStop(0, '#9A8061'); g.addColorStop(1, '#5E4D39'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.globalAlpha = 0.08; ctx.strokeStyle = C.cream; ctx.lineWidth = 40; const o = (t * 40) % 160; for (let x = -H + o; x < W + H; x += 160) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + H * 0.6, H); ctx.stroke(); } ctx.restore();
  vignette(0.45); }
function dust(t, rgba) { for (let k = 0; k < 40; k++) { const x = rnd(k) * W + Math.sin(t * 0.3 + k) * 30, y = (rnd(k + 50) * H - t * (12 + rnd(k + 9) * 30)) % H; const yy = y < 0 ? y + H : y;
  ctx.fillStyle = rgba + (0.15 + 0.35 * rnd(k + 3)) + ')'; ctx.beginPath(); ctx.arc(x, yy, 1.5 + rnd(k + 7) * 2.5, 0, 7); ctx.fill(); } }
function sweep(t, t0, col = 'rgba(248,246,243,0.16)') { const p = prog(t, t0, 0.9); if (p <= 0 || p >= 1) return; const x = -400 + p * (W + 800);
  const g = ctx.createLinearGradient(x - 200, 0, x + 200, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, col); g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.save(); ctx.fillStyle = g; ctx.translate(x, 0); ctx.rotate(0.2); ctx.fillRect(-200, -400, 400, H + 800); ctx.restore(); }

function stamp(str, x, y, t, t0, o = {}) { if (t < t0) return; const p = prog(t, t0, 0.22), k = 1.9 - 0.9 * eOut(p), size = o.size || 110; F(800, size); const w = ctx.measureText(str).width + 80, h = size * (/[ÉÈÊÀÂÔÙÛÎÏÇ]/.test(str) ? 1.6 : 1.25);
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot === undefined ? -0.08 : o.rot); ctx.scale(k, k); ctx.globalAlpha = clamp(p * 4);
  if (o.fill) { ctx.fillStyle = o.fill; rrect(-w / 2, -h / 2, w, h, 14); ctx.fill(); } ls(o.color || C.bronzeL, 10); rrect(-w / 2 + 10, -h / 2 + 10, w - 20, h - 20, 10); ctx.stroke();
  text(str, 0, size * (/[ÉÈÊÀÂÔÙÛÎÏÇ]/.test(str) ? 0.46 : 0.36), size, { color: o.color || C.bronzeL, shadow: o.fill ? null : SH }); ctx.restore(); }
const A = (s) => S0(s) - 0.12;                          // début du plan
function at(s, re, k) { return wt(s, re, k) - 0.06; }
const SH = 'rgba(0,0,0,.85)';
const GRADE = 'saturate(0.86) contrast(1.06) brightness(1.03) sepia(0.08)';   // « LUT neutre » : homogénéise les photos d'époques différentes
const BW = 'grayscale(1) contrast(1.12) brightness(0.95)';

// ---------- photos ----------
function pic(name, x, y, w, h, o = {}) { const im = PH[name]; if (!im) return; const r = o.r === undefined ? 18 : o.r;
  ctx.save(); rrect(x, y, w, h, r); ctx.clip(); const z = o.z || 1, s = Math.max(w / im.width, h / im.height) * z, dw = im.width * s, dh = im.height * s;
  const fx = o.fx === undefined ? 0.5 : o.fx, fy = o.fy === undefined ? 0.5 : o.fy;
  ctx.filter = o.filter || GRADE; ctx.globalAlpha *= o.a === undefined ? 1 : o.a; ctx.drawImage(im, x + (w - dw) * fx + (o.px || 0), y + (h - dh) * fy + (o.py || 0), dw, dh); ctx.filter = 'none';
  if (o.dark) { ctx.fillStyle = `rgba(10,10,10,${o.dark})`; ctx.fillRect(x, y, w, h); } ctx.restore();
  if (o.frame !== false) { ctx.save(); ctx.globalAlpha *= o.a === undefined ? 1 : o.a; ls(o.frameCol || C.bronze, 4); rrect(x, y, w, h, r); ctx.stroke(); ctx.restore(); } }
function fullPic(t, s, name, o = {}) { const kb = eIO(prog(t, A(s), 3)); pic(name, 0, 0, W, H, { r: 0, frame: false, z: 1.04 + 0.06 * kb, dark: 0.5, ...o }); vignette(0.5); }
function bgBase(t) { bgDark(t, W / 2, 900); }
function dateDrop(str, t, t0, y, size = 320) { if (t < t0) return; const p = prog(t, t0, 0.45), b = p < 0.6 ? eIn(p / 0.6) : 1 - 0.12 * Math.sin((p - 0.6) / 0.4 * Math.PI) * (1 - p);
  const yy = y - 520 * (1 - b); text(str, W / 2, yy, size, { color: C.bronzeL, shadow: SH, a: clamp(p * 5) }); }
function arrow(x, y0, y1, t, t0, col = C.bronzeL, lw = 14) { if (t < t0) return; const p = eOut(prog(t, t0, 0.35)), y = y0 + (y1 - y0) * p, d = Math.sign(y1 - y0);
  ls(col, lw); ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x, y); ctx.moveTo(x - 34, y - 34 * d); ctx.lineTo(x, y); ctx.lineTo(x + 34, y - 34 * d); ctx.stroke(); }
function rule(y, t, t0, w = 420) { if (t < t0) return; const q = eOut(prog(t, t0, 0.4)); ctx.fillStyle = C.bronze; ctx.fillRect(W / 2 - w / 2 * q, y, w * q, 6); }
function slide(t, t0, from = 1, d = 0.35) { return (1 - eOut(prog(t, t0, d))) * from * W; }   // décalage horizontal d'une entrée en slide
function bigNum(n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '\u202F'); }
function twoTone(a, b, y, size, t, t0) { if (t < t0) return; const p = popIn(t, t0); F(800, size); const wa = ctx.measureText(a + ' ').width, wb = ctx.measureText(b).width, x = W / 2 - (wa + wb) / 2;
  ctx.save(); ctx.globalAlpha *= p.a; scaled(W / 2, y, p.k, () => { text(a, x, y, size, { align: 'left', color: C.cream, shadow: SH, stroke: 6, strokeColor: 'rgba(0,0,0,.6)' }); text(b, x + wa, y, size, { align: 'left', color: C.bronzeL, shadow: SH, stroke: 6, strokeColor: 'rgba(0,0,0,.6)' }); }); ctx.restore(); }
function shakeAt(t, t0, d = 0.35, amp = 14) { const p = (t - t0) / d; if (p < 0 || p > 1) return [0, 0]; const e = (1 - p) * amp; return [Math.sin(t * 90) * e, Math.cos(t * 77) * e]; }
function tones(parts, y, size, t, t0, o = {}) { if (t < t0) return; const p = popIn(t, t0); F(800, size); const sp = ctx.measureText(' ').width;
  const ws = parts.map(([s]) => ctx.measureText(s).width), tot = ws.reduce((a, b) => a + b, 0) + sp * (parts.length - 1); let x = W / 2 - tot / 2;
  ctx.save(); ctx.globalAlpha *= p.a; scaled(W / 2, y, p.k, () => { parts.forEach(([s, col], i) => { text(s, x, y, size, { align: 'left', color: col, shadow: SH, stroke: Math.max(5, size * 0.06), strokeColor: 'rgba(0,0,0,.6)' }); x += ws[i] + sp; }); }); ctx.restore(); }
// ---------- découpage : une scène par ligne de script.txt ----------
let ORD = null; const order = () => ORD || (ORD = [...new Set(WORDS.map((w) => w.s))].sort((a, b) => S0(a) - S0(b)));
function sceneAt(t) { const o = order(); let s = o[0]; for (const k of o) if (t >= S0(k) - 0.12) s = k; return s; }
const eur = (n) => bigNum(n) + '\u202F€';

// ---------- éléments de mise en scène ----------
function slam(str, x, y, size, t, t0, col = C.bronzeL) { if (t < t0) return; const p = prog(t, t0, 0.22), k = 2.1 - 1.1 * eOut(p);
  ctx.save(); ctx.globalAlpha = clamp(p * 5); scaled(x, y - size * 0.35, k, () => text(str, x, y, size, { color: col, shadow: SH, stroke: Math.max(6, size * 0.05), strokeColor: 'rgba(0,0,0,.55)' })); ctx.restore(); }
function strike(x0, x1, y, t, t0, col = C.bronzeL) { if (t < t0) return; const p = eOut(prog(t, t0, 0.3)); ls(col, 12); ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x0 + (x1 - x0) * p, y - 18 * p); ctx.stroke(); }
function hline(y, t, t0, w = 760, d = 0.6) { if (t < t0) return; const q = eIO(prog(t, t0, d)); ctx.fillStyle = C.bronze; ctx.fillRect(W / 2 - w / 2, y, w * q, 5); }
function counterNum(to, t, t0, y, size, d = 1.2, col = C.bronzeL) { if (t < t0) return; const n = to * eOut(prog(t, t0, d)), done = t >= t0 + d;
  const k = done ? 1 + 0.06 * (1 - eOut(prog(t, t0 + d, 0.3))) : 1; scaled(W / 2, y - size * 0.35, k, () => text(eur(n), W / 2, y, size, { color: col, shadow: SH, stroke: 6, strokeColor: 'rgba(0,0,0,.5)' })); }
function darkPhoto(t, name, s, o = {}) { const kb = prog(t, A(s), 4); pic(name, 0, 0, W, H, { r: 0, frame: false, z: 1.05 + 0.07 * kb, fx: o.fx, fy: o.fy, filter: o.filter, dark: o.dark === undefined ? 0.5 : o.dark }); vignette(0.55); }
function scrim(y0, y1, a = 0.85) { const g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, 'rgba(10,10,10,0)'); g.addColorStop(0.3, `rgba(10,10,10,${a})`); g.addColorStop(0.7, `rgba(10,10,10,${a})`); g.addColorStop(1, 'rgba(10,10,10,0)'); ctx.fillStyle = g; ctx.fillRect(0, y0, W, y1 - y0); }

// ---------- écran de fin : logo, nom, appel à s'abonner, Guillaume détouré ----------
const TEND = () => R.finLine === null || R.finLine === undefined ? VEND + 0.15 : A(R.finLine);
function fin(t) { bgBase(t); const a = TEND(); glow(W / 2, 1400, 700, '139,115,85', 0.3); const im = PH.me;
  if (im) { const p = eOut(prog(t, a + 0.15, 0.5)), sw = 800, sh = 1480, dw = 600, dh = dw * sh / sw; ctx.save(); ctx.globalAlpha = p; ctx.shadowColor = 'rgba(0,0,0,.7)'; ctx.shadowBlur = 50;
    ctx.filter = 'saturate(0.82) contrast(1.04)'; ctx.drawImage(im, 80, 0, sw, sh, W / 2 - dw / 2 - 8, 1000 + (1 - p) * 120, dw, dh); ctx.restore();
    const g = ctx.createLinearGradient(0, 1500, 0, H); g.addColorStop(0, 'rgba(10,10,10,0)'); g.addColorStop(1, 'rgba(10,10,10,.92)'); ctx.fillStyle = g; ctx.fillRect(0, 1500, W, 420); }
  if (logoFull.width) { const lw = 620, la = eOut(prog(t, a, 0.4)); ctx.save(); ctx.globalAlpha = la; scaled(W / 2, 400, 0.92 + 0.08 * la, () => ctx.drawImage(logoFull, W / 2 - lw / 2, 400 - lw * logoFull.height / logoFull.width / 2, lw, lw * logoFull.height / logoFull.width)); ctx.restore(); }
  hline(500, t, a + 0.15, 420, 0.4); tag('GUILLAUME HERBIN', t, a + 0.25, 620, 76, C.cream, { shadow: SH }); tag('FONDATEUR DU PROGRAMME FORGE', t, a + 0.35, 700, 44, C.bronzeL, { shadow: SH, track: 1 });
  // appel à l'action : R.finCta = [[texte, regex du mot de la voix qui le déclenche], ...] ; par défaut, l'abonnement
  (R.finCta || [['ABONNE-TOI POUR APPRENDRE LE MÉTIER', null]]).forEach(([str, re], k) => chip(str, W / 2, 840 + k * 110, t, re ? at(R.finLine, re) : a + 0.5 + k * 0.1, { size: 40 })); }

// ---------- accroche incrustée (versions de test : 3 premières secondes, par-dessus le plan 1) ----------
function fitTones(parts, y, size, t, t0, maxW = 900) { F(800, size); const sp = ctx.measureText(' ').width;
  const tot = parts.reduce((m, [s]) => m + ctx.measureText(s).width, 0) + sp * (parts.length - 1); tones(parts, y, tot > maxW ? size * maxW / tot : size, t, t0); }
function hookOverlay(t) { const L = HOOK && R.hooks && R.hooks[HOOK]; if (!L || t > 3.1) return; const a = t < 2.8 ? 1 : 1 - prog(t, 2.8, 0.3);
  const n = L.length, step = n > 3 ? 110 : 120, size = n > 3 ? 98 : 108, top = 240, h = n * step + 70;
  ctx.save(); ctx.globalAlpha = a * clamp(t / 0.12 + 0.6); ctx.fillStyle = 'rgba(10,10,10,.8)'; rrect(60, top, 960, h, 28); ctx.fill(); ctx.fillStyle = C.bronze; ctx.fillRect(440, top, 200, 6); ctx.restore();
  ctx.save(); ctx.globalAlpha = a; L.forEach((parts, k) => fitTones(parts, top + 140 + k * step, size, t, k * 0.12)); ctx.restore(); }

// ---------- sous-titres mot à mot (tiers inférieur, au-dessus des 250 px réservés à l'interface) ----------
const SUB_Y = 1560; let CHUNKS = null;
function buildChunks() { CHUNKS = []; for (let s = 0; s < T.lines.length; s++) { const ws = WORDS.filter((w) => w.s === s); let cur = [];
  const flush = () => { if (cur.length) CHUNKS.push({ s, words: cur }); cur = []; };
  ws.forEach((w, k) => { cur.push(w); const punct = /[,.?:!]$/.test(w.w), nx = ws[k + 1]; const numJoin = nx && /^\d/.test(w.w) && /^(\d|euros?)/.test(nx.w);
    if (punct) { flush(); return; } if (numJoin) return; if (cur.length >= 3) flush(); }); flush(); }
  CHUNKS.forEach((c) => { c.start = c.words[0].start - 0.05; });
  CHUNKS.forEach((c, k) => { const nx = CHUNKS[k + 1]; c.end = nx ? Math.min(nx.start, c.words[c.words.length - 1].end + 0.6) : c.words[c.words.length - 1].end + 0.5; }); }
function subtitles(t) {
  if (!CHUNKS) buildChunks(); const ch = CHUNKS.find((c) => t >= c.start && t < c.end); if (!ch || (R.hideSubs && R.hideSubs.has(ch.s))) return;
  F(800, 66); const toks = ch.words.map((w) => ({ w, s: w.w.replace(/[.,:]$/, '').toUpperCase() })).filter((o) => o.s.trim());
  let tot = toks.reduce((m, o) => m + ctx.measureText(o.s).width, 0) + ctx.measureText(' ').width * (toks.length - 1); let size = 66;
  if (tot > 860) { size = 66 * 860 / tot; F(800, size); tot = toks.reduce((m, o) => m + ctx.measureText(o.s).width, 0) + ctx.measureText(' ').width * (toks.length - 1); }
  let x = W / 2 - tot / 2; ctx.save(); ctx.textAlign = 'left'; ctx.lineJoin = 'round';
  for (const o of toks) { const said = t >= o.w.start - 0.03, cur = said && t < o.w.end + 0.05, key = R.keyw.test(o.w.w); ctx.globalAlpha = said ? 1 : 0.5;
    const ww = ctx.measureText(o.s).width, k = cur ? 1 + 0.1 * (1 - eOut(prog(t, o.w.start - 0.03, 0.18))) : 1;
    ctx.save(); ctx.translate(x + ww / 2, SUB_Y - size * 0.35); ctx.scale(k, k); ctx.translate(-(x + ww / 2), -(SUB_Y - size * 0.35));
    ctx.shadowColor = 'rgba(0,0,0,.9)'; ctx.shadowBlur = 16; ctx.lineWidth = 10; ctx.strokeStyle = '#000'; ctx.strokeText(o.s, x, SUB_Y); ctx.shadowBlur = 0;
    ctx.fillStyle = said && key ? C.bronzeL : C.cream; ctx.fillText(o.s, x, SUB_Y); ctx.restore(); x += ctx.measureText(o.s + ' ').width; }
  ctx.restore(); }

// ---------- moteur : coupe (flash + punch-in), relances sur les mots clés, accroche, sous-titres, grain ----------
function subAt(s, re) { const w = wf(s, re); return w ? w.start - 0.06 : 1e9; }
let SC = null; const SUBCUTS = () => SC || (SC = (R.subcuts || []).map(([s, re]) => subAt(s, re)));
let KC = null; const KICKS = () => KC || (KC = (R.kicks || []).filter(([s]) => wd(s, 0)).map(([s, re]) => (wf(s, re) || wd(s, -1)).start));
async function renderAt(t) {
  if (!T) return; ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none'; ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H);
  const end = t >= TEND(), s = end ? -1 : sceneAt(t), a = end ? TEND() : A(s); const sc = end ? null : SUBCUTS().filter((x) => x <= t && x > a).pop(), a2 = sc || a;
  const cut = end || (s !== order()[0] && (!R.cont.has(s) || sc)), punch = cut ? 0.08 * (1 - eOut(prog(t, a2, 0.28))) : 0; let kick = 0;
  for (const tk of KICKS()) { const d = t - tk; if (d >= 0 && d < 0.35) kick = Math.max(kick, 0.04 * Math.sin(Math.PI * d / 0.35)); }
  const [sx, sy] = R.shake ? R.shake(t, s) : [0, 0];
  const z = 1 + punch + kick; ctx.save(); ctx.translate(W / 2 + sx, H / 2 + sy); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2);
  if (end) fin(t); else R.scenes[s](t); ctx.restore();
  if (cut) { const p = prog(t, a2, 0.1); if (p < 1) { ctx.fillStyle = `rgba(248,246,243,${0.14 * (1 - p)})`; ctx.fillRect(0, 0, W, H); } }
  hookOverlay(t); if (!end) subtitles(t); grain(t, 0.06);
}
window.renderAt = renderAt;
window.ready.then(() => { if (!new URLSearchParams(location.search).has('capture')) { const t0 = performance.now(); const loop = async () => { await renderAt(((performance.now() - t0) / 1000) % DUR); requestAnimationFrame(loop); }; loop(); } });
