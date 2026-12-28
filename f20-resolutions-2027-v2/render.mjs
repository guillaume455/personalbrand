// node render.mjs <out.mp4> [audio]         rendu complet, 30 i/s (FMT=45 pour 1080x1350, défaut 1080x1920)
// node render.mjs --stills <dir> t1,t2     images fixes
// node render.mjs --cues <out.json>          événements sonores calculés par la page (pour mix.py)
// V=A|B|C|D choisit la variante (accroche et chute), défaut A
// Servir ce dossier : python3 -m http.server 8773
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)(process.env.PW || 'playwright');
import { spawn } from 'child_process';
import fs from 'fs';
const a = process.argv.slice(2); const STILLS = a[0] === '--stills', CUES = a[0] === '--cues';
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: process.env.FMT === '45' ? 1350 : 1920 } });
p.on('pageerror', (e) => console.error('PAGEERR', e.message));
p.on('response', (r) => { if (r.status() >= 400) console.error('HTTP', r.status(), r.url()); });
await p.goto('http://127.0.0.1:8773/reel.html?f=' + (process.env.FMT || '916') + '&v=' + (process.env.V || 'A')); await p.evaluate(() => window.ready);
const D = await p.evaluate(() => window.DURATION);
const shot = async (t) => { await p.evaluate((x) => window.renderAt(x), t); return p.locator('#c').screenshot({ type: 'jpeg', quality: 93 }); };
if (CUES) fs.writeFileSync(a[1], JSON.stringify(await p.evaluate(() => window.CUES), null, 1));
else if (STILLS) { fs.mkdirSync(a[1], { recursive: true }); for (const t of a[2].split(',').map(Number)) fs.writeFileSync(`${a[1]}/f_${t.toFixed(2)}.jpg`, await shot(t)); }
else { const n = Math.round(D * 30);
  // métadonnées supprimées (brief : test d'accroches). une seule passe d'encodage : images + son (a[1], optionnel) muxés directement en H.264 CRF 17 slow + AAC 192 kbps
  const aud = a[1] ? ['-i', a[1], '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest'] : [];
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', ...aud, '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30', '-map_metadata', '-1', '-map_chapters', '-1', '-fflags', '+bitexact', '-flags:v', '+bitexact', '-flags:a', '+bitexact', '-movflags', '+faststart', a[0]], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) { const buf = await shot(i / 30); if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r)); if (i % 300 === 0) console.log(i, '/', n); }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r)); }
console.log('DURATION', D); await b.close();
