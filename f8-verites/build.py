#!/usr/bin/env python3
"""Reel « Ma pire marge » (série « Je me suis fait avoir », épisode 3) : one source for the whole film.

Every animation of every scene is placed on a WORD of the voice (at("virement"), at("même", 2)...), never on a fixed
second. The word timings come from one file:
  - assets/audio/voix-montage-mots.json when the real voice is there (align.py writes it), or
  - a provisional timing spread over the brief's windows (0-3, 3-13, 13-22, 22-28, 28-40, 40-48, 48-61, 61-66 s).
So when the final voice arrives (or changes), run: python3 align.py && python3 build.py && bash assemble.sh
and every scene, cut, subtitle and sound effect lands back on the voice.

Usage: python3 build.py [--provisional]
Writes: compositions/frames/*.html, STORYBOARD.md, timings.json, assets/audio/sfx-events.json
"""
import json, os, re, shutil, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "charte"))
import charte   # colours, fonts and logo of the charte chosen by CHARTE (perso by default): charte/<name>.json

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
REAL = "assets/audio/voix-montage-mots.json"
TAIL = 0.9          # hold after the last word (end card), no long silence
FPS = 30

# ---------------------------------------------------------------------------------------------------------------------
# The voice, scene by scene, cut into subtitle chunks (2 to 5 words). *word* = key word (orange). ~ glues two tokens
# into one subtitle word (« 10~000 », « voitures~? »). Numbers are spoken « dix mille », « deux mille vingt-six ».
SCENES = [
 dict(id="01-hook", name="40 heures, 0 euro", window=(0, 6), chunks=['Tu peux travailler', '*40* heures', 'dans la *semaine*', 'et ne pas gagner', 'un seul *euro*.', 'Bienvenue', 'dans le commerce', '*automobile*.']),
 dict(id="02-intro", name="16 ans, 3 vérités", window=(6, 13), chunks=['Ça fait *16* ans', 'que je fais ce métier.', 'Et il y a *3* vérités', 'que *personne*', 'ne te raconte', 'avant de te *lancer*.']),
 dict(id="03-rien", name="1 : travailler pour rien", window=(13, 23), chunks=['La *première*~:', 'tu vas parfois', 'travailler pour *rien*.', 'Tu fais les *photos*,', "tu prépares *l'annonce*,", 'tu trouves un *acheteur*…', 'Et au dernier moment,', 'le propriétaire décide', 'de *garder* sa voiture.']),
 dict(id="04-non", name="2 : savoir dire non", window=(23, 33), chunks=['La *deuxième*~:', 'accepter tous les mandats', 'est une *erreur*.', 'Une voiture trop *chère*,', 'un *modèle*', 'qui ne se vend pas,', 'un vendeur qui refuse', 'de *négocier*.', 'Parfois, pour gagner', "de l'argent,", 'il faut savoir dire *non*.']),
 dict(id="05-regularite", name="3 : semaines sans vente", window=(33, 42), chunks=['La *troisième*~:', 'tu vas connaître', 'des *semaines*', 'sans *aucune* vente.', 'Et la semaine *suivante*,', 'tu peux en *faire* trois.', 'Ce qui fait la *différence*,', "ce n'est pas la *chance*.", "C'est la *régularité*."]),
 dict(id="06-modele", name="Le modèle", window=(42, 52), chunks=['*Pourtant*,', 'si je devais repartir', 'de *zéro* demain,', 'je choisirais encore', 'ce *modèle*.', 'Pas de *stock* à financer.', 'Pas de *crédit*', 'pour acheter des voitures.', "Pas d'argent *bloqué*.", 'Tu gagnes grâce', 'à tes *compétences*,', 'pas grâce à ton *capital*.']),
 dict(id="07-fin", name="Et toi ?", window=(52, 60), chunks=["Ce n'est pas", "de l'argent *facile*.", "C'est un *vrai* métier.", "Et ça s'apprend.", 'Et *toi*,', 'tu serais capable', 'de travailler', 'une *semaine* entière', 'sans savoir', 'combien tu vas *gagner*~?']),
]
SPOKEN_SYL = {'40': 2, '16': 1, '3': 1, 'guillaumeherbin': 4}
RED = "⟦ALERT⟧"   # dark red: temperature gauge and cylinder heads only

def norm(tok):
    return re.sub(r"[^\w'’-]", "", tok.lower().replace("*", "").replace("~", ""))


def display(tok):
    return tok.replace("*", "").replace("~", " ")


def syl(tok):
    n = norm(tok)
    if n in SPOKEN_SYL:
        return SPOKEN_SYL[n]
    w = n.rstrip("s").rstrip("e") or n
    return max(1, len(re.findall(r"[aeiouyàâéèêëîïôûùü]+", w)))


def scene_tokens(sc):
    return [t for ch in sc["chunks"] for t in ch.split(" ") if t]


def all_tokens():
    """the whole voice text as tokens, in order (align.py uses it)"""
    return [t for sc in SCENES for t in scene_tokens(sc)]


def provisional():
    words = []
    for sc in SCENES:
        a, b = sc["window"]
        toks = scene_tokens(sc)
        pause = [0.30 if re.search(r"[.?!:]$", display(t)) else 0.14 if display(t).endswith(",") else 0 for t in toks]
        pause[-1] = 0
        lead, tail = 0.15, 0.35
        per = (b - a - lead - tail - sum(pause)) / sum(syl(t) for t in toks)
        t = a + lead
        for tok, p in zip(toks, pause):
            d = syl(tok) * per
            words.append({"w": tok, "start": round(t, 3), "end": round(t + d, 3)})
            t += d + p
    return {"duration": SCENES[-1]["window"][1], "words": words}


def snap(t):
    return round(round(t * FPS) / FPS, 3)


def load_words():
    if "--provisional" not in sys.argv and os.path.exists(REAL):
        d = json.load(open(REAL, encoding="utf-8"))
        toks = all_tokens()
        if [norm(w["w"]) for w in d["words"]] != [norm(t) for t in toks]:
            raise SystemExit(f"build: {REAL} does not carry the text of SCENES (re-run align.py)")
        return d, False
    return provisional(), True


def boundaries(d, prov):
    words = d["words"]
    starts, k = [], 0
    for sc in SCENES:
        n = len(scene_tokens(sc))
        starts.append((k, k + n)); k += n
    if prov:
        b = [sc["window"][0] for sc in SCENES] + [SCENES[-1]["window"][1]]
    else:
        b = [0.0]
        for (i, j), (i2, _) in zip(starts, starts[1:]):
            prev_end, nxt = words[j - 1]["end"], words[i2]["start"]
            b.append(snap(max(prev_end + 0.03, nxt - 0.10)))
        b.append(snap(words[-1]["end"] + TAIL))
    return b, starts


# ---------------------------------------------------------------------------------------------------------------------
# shared components (§ = the frame's id prefix, r1- ... r8-)

SHARED_CSS = r"""
⟦FONT_FACES⟧    #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; color: ⟦TEXT⟧;
      font-family: ⟦FU⟧, sans-serif; -webkit-font-smoothing: antialiased; }
    .§ground { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: #0A0A0A; overflow: hidden; }
    .§halo { position: absolute; width: 1200px; height: 1200px; margin: -600px 0 0 -600px; border-radius: 50%;
      background: radial-gradient(closest-side, rgba(⟦HALO_RGB⟧,0.15) 0%, rgba(⟦HALO_RGB⟧,0.09) 38%, rgba(⟦HALO_RGB⟧,0.03) 70%, rgba(⟦HALO_RGB⟧,0) 100%); }
    .§grain { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0.04; mix-blend-mode: screen; pointer-events: none;
      background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='g'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/><feColorMatrix type='saturate' values='0'/></filter><rect width='100%25' height='100%25' filter='url(%23g)'/></svg>");
      background-size: 240px 240px; }
    .§cam { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 540px 900px; }
    .§hudcam { transform-origin: 540px 600px; }
    .§abs { position: absolute; }

    /* title: Anton caps, white, centred (title zone y 260-640), orange stroke drawn under the last line */
    .§title { position: absolute; left: 60px; width: 960px; text-align: center; font-family: ⟦FT⟧, sans-serif; line-height: 1.2;
      text-transform: uppercase; color: ⟦TEXT⟧; white-space: nowrap; }
    .§tline { position: relative; display: inline-block; opacity: 0; }
    .§stilt { position: absolute; left: -0.078em; right: -0.078em; bottom: -0.02em; height: 0.11em; display: block;
      transform: rotate(-1.5deg); transform-origin: 0 50%; }
    .§stk { position: absolute; left: 0; top: 0; width: 100%; height: 100%; display: block; background: ⟦LINE⟧;
      border-radius: 999px; clip-path: polygon(0 0, 100% 32%, 100% 68%, 0 100%); transform-origin: 0 50%; transform: scaleX(0); }

    /* cash-register counter: one rolling column per digit */
    .§odo { display: inline-block; white-space: nowrap; line-height: 1.15em; height: 1.15em; vertical-align: top; }
    .§oc { display: inline-block; height: 1.15em; overflow: hidden; vertical-align: top; }
    .§ocol { display: block; }
    .§ocol span { display: block; height: 1.15em; line-height: 1.15em; text-align: center; }
    .§os { display: inline-block; height: 1.15em; line-height: 1.15em; vertical-align: top; }

    /* the stage: two buyers, the car between them */
    .§floor { position: absolute; left: 40px; top: 1081px; width: 960px; height: 3px;
      background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.14) 20%, rgba(255,255,255,0.14) 80%, rgba(255,255,255,0)); }
    .§person { position: absolute; transform-origin: 50% 100%; }
    .§pl { position: absolute; left: 0; top: 0; width: 100%; height: 100%; overflow: visible; }
    .§pgrey { fill: #2b2b2b; }
    .§pwhite { fill: ⟦TEXT⟧; opacity: 0; }
    .§porange { fill: ⟦LINE⟧; opacity: 0; }
    .§glow { position: absolute; width: 420px; height: 420px; border-radius: 50%; opacity: 0;
      background: radial-gradient(closest-side, rgba(⟦HALO_RGB⟧,0.55), rgba(⟦HALO_RGB⟧,0.18) 55%, rgba(⟦HALO_RGB⟧,0)); }
    .§car { position: absolute; transform-origin: 50% 100%; }
    .§car svg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; overflow: visible; fill: none;
      stroke-linecap: round; stroke-linejoin: round; }

    /* subtitles: the voice word by word in the band y 1260-1440, the key word turns orange */
    .§sub { position: absolute; left: 0; top: 1260px; width: 1080px; height: 180px; pointer-events: none; }
    .§chunk { position: absolute; left: 40px; top: 55px; width: 1000px; text-align: center; white-space: nowrap;
      font: 700 76px/90px ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; text-shadow: 0 3px 18px rgba(0,0,0,0.7); }
    .§w { display: inline-block; opacity: 0; }
"""

SHARED_JS = r"""
      var root = document.querySelector('[data-composition-id="' + FID + '"]');
      function $(id) { var e = root.querySelector("#" + P + id); if (!e) throw new Error(FID + ": #" + P + id + " missing"); return e; }
      var tl = gsap.timeline({ paused: true });
      // word cues: at("virement") = local start of that word in this scene, at("même", 2) = its 2nd occurrence
      function at(w, n) { n = n || 1; var k = 0; for (var i = 0; i < W.length; i++) { if (W[i][0] === w && ++k === n) return W[i][1]; } throw new Error(FID + ": cue " + w + " #" + n); }
      function atEnd(w, n) { n = n || 1; var k = 0; for (var i = 0; i < W.length; i++) { if (W[i][0] === w && ++k === n) return W[i][2]; } throw new Error(FID + ": cue " + w + " #" + n); }
      // state-tracked tweens: every tween is a fromTo from the last known value (seek-safe)
      var S = {};
      function cur(id) { return S[id] || (S[id] = { x: 0, y: 0, scale: 1, rotation: 0, opacity: 1 }); }
      function init(id, p) { var c = cur(id); for (var k in p) c[k] = p[k]; }
      function pre(id, p) { init(id, p); tl.set($(id), p, 0); }
      function go(id, p, t, d, ease) {
        var c = cur(id), from = {}, to = { duration: d == null ? 0.3 : d, ease: ease || "power3.out", immediateRender: false };
        for (var k in p) { from[k] = (k in c) ? c[k] : 0; to[k] = p[k]; c[k] = p[k]; }
        tl.fromTo($(id), from, to, Math.max(0, t));
      }
      function slam(id, t, o) {
        o = o || {}; var c = cur(id);
        tl.fromTo($(id), { opacity: 0, scale: o.s || 1.25, filter: "blur(10px)" },
          { opacity: 1, scale: 1, filter: "blur(0px)", duration: o.d || 0.18, ease: "expo.out", immediateRender: false }, Math.max(0, t));
        c.opacity = 1; c.scale = 1;
      }
      function stroke(tid, t) {
        tl.fromTo($(tid + "-s"), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t));
      }
      function draw(id, t, d, ease) {
        var el = $(id), len = 1000;
        try { len = Math.ceil(el.getTotalLength()) + 2; } catch (e) {}
        el.style.strokeDasharray = len; el.style.strokeDashoffset = len;
        tl.fromTo(el, { strokeDashoffset: len }, { strokeDashoffset: 0, duration: d || 0.3, ease: ease || "power3.out", immediateRender: false }, Math.max(0, t));
      }
      function cam(x, y, s, t, d, ease) { go("cran", { x: x, y: y, scale: s }, t, d || 0.45, ease || "power3.inOut"); }
      function shake(id, t, amp) {
        var e = $(id), a = amp || 14, k = [a, -a * 0.8, a * 0.55, -a * 0.3, 0];
        for (var i = 0; i < k.length; i++) tl.fromTo(e, { x: i ? k[i - 1] : 0 }, { x: k[i], duration: 0.045, ease: "sine.inOut", immediateRender: false }, t + i * 0.045);
      }
      function wobble(id, t, deg) {
        var e = $(id), a = deg || 4, k = [a, -a, a * 0.6, -a * 0.4, 0];
        for (var i = 0; i < k.length; i++) tl.fromTo(e, { rotation: i ? k[i - 1] : 0 }, { rotation: k[i], duration: 0.06, ease: "sine.inOut", immediateRender: false }, t + i * 0.06);
      }
      // a buyer's light: grey | white | orange | dim
      function lit(p, m, t, d) {
        d = d || 0.3;
        go(p + "-w", { opacity: m === "white" ? 1 : 0 }, t, d);
        go(p + "-o", { opacity: m === "orange" ? 1 : 0 }, t, d);
        go(p + "-glow", { opacity: m === "orange" ? 1 : 0 }, t, d);
        go(p, { opacity: m === "dim" ? 0.3 : 1 }, t, d);
      }
      // cash-register counter: every digit column rolls to its target, the two last spin twice
      var O = {};
      function odo(id, t, d, o) {
        o = o || {}; var el = $(id);
        var to = (o.to || el.getAttribute("data-to")).replace(/\D/g, "");
        var cols = el.querySelectorAll(".odo-col"), n = cols.length, st = O[id], i;
        if (to.length !== n) throw new Error(FID + ": odo " + id + " digits " + to);
        if (!st) {
          var fr = (o.from || "").replace(/\D/g, ""); while (fr.length < n) fr = "0" + fr;
          st = O[id] = { pos: [], op: [] };
          for (i = 0; i < n; i++) { st.pos[i] = +fr[i]; st.op[i] = 1; tl.set(cols[i], { yPercent: -100 * st.pos[i] / 30 }, 0); }
        }
        var lead = true;
        for (i = 0; i < n; i++) {
          var a = st.pos[i] % 10, b = +to[i], low = n - i <= 2;
          var spin = a !== b || (low && o.spinLow !== false);
          var ib = spin ? b + 10 * (low ? 2 : 1) : a;
          if (b !== 0) lead = false;
          if (ib !== a) tl.fromTo(cols[i], { yPercent: -100 * a / 30 }, { yPercent: -100 * ib / 30,
            duration: d * (0.5 + 0.5 * (i + 1) / n), ease: "power3.out", immediateRender: false }, Math.max(0, t));
          st.pos[i] = ib;
          if (o.dimLead) {
            var op = lead && i < n - 1 ? 0.12 : 1;
            if (op !== st.op[i]) { tl.fromTo(cols[i].parentNode, { opacity: st.op[i] }, { opacity: op, duration: 0.2, immediateRender: false }, op < 1 ? t + d * 0.7 : t); st.op[i] = op; }
          }
        }
      }
      // subtitles: each word 1 frame before its cue, the chunk leaves at data-out
      function subs() {
        Array.prototype.forEach.call($("sub").querySelectorAll(".sub-chunk"), function (ch) {
          Array.prototype.forEach.call(ch.querySelectorAll(".sub-w"), function (w) {
            var t = Math.max(0, parseFloat(w.getAttribute("data-cue")) - 1 / 30);
            tl.fromTo(w, { opacity: 0, y: 14, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.12, ease: "power3.out", immediateRender: false }, t);
            if (w.classList.contains("sub-key")) tl.fromTo(w, { color: "⟦TEXT⟧" }, { color: "⟦LINE⟧", duration: 0.12, ease: "power3.out", immediateRender: false }, t);
          });
          var out = ch.getAttribute("data-out");
          if (out) tl.fromTo(ch, { opacity: 1, filter: "blur(0px)" }, { opacity: 0, filter: "blur(6px)", duration: 0.1, ease: "power3.out", immediateRender: false }, parseFloat(out));
        });
      }
"""

PERSON = '<circle cx="100" cy="62" r="46"/><path d="M14 300 C14 196 52 146 100 146 C148 146 186 196 186 300 Z"/>'
CAR_SIDE = ('<path d="M28 128 L24 100 Q26 84 46 80 L118 70 L168 34 Q178 27 192 27 L276 27 Q294 27 306 40 L340 74 '
            'L366 80 Q384 85 384 102 L382 128 L336 128"/><path d="M64 128 L24 128"/><path d="M126 128 L274 128"/>'
            '<circle cx="95" cy="128" r="30"/><circle cx="305" cy="128" r="30"/><circle cx="95" cy="128" r="7"/>'
            '<circle cx="305" cy="128" r="7"/><path d="M136 70 L174 40 Q180 36 190 36 L234 36 L234 70 Z"/>'
            '<path d="M248 36 L272 36 Q286 36 296 46 L320 70 L248 70 Z"/>')


def odo(id_, text, cls="", style=""):
    parts = []
    for ch in text:
        if ch.isdigit():
            col = "".join(f"<span>{d % 10}</span>" for d in range(30))
            parts.append(f'<span class="§oc"><span class="§ocol odo-col">{col}</span></span>')
        else:
            parts.append(f'<span class="§os">{"&nbsp;" if ch == " " else ch}</span>')
    st = f' style="{style}"' if style else ""
    return f'<span id="§{id_}" class="§odo {cls}" data-to="{text}"{st}>{"".join(parts)}</span>'


def title(tid, lines, top, size=120, extra=""):
    """lines: list of html strings or (html, font-size) pairs; the stroke goes under the last line"""
    out = []
    for i, l in enumerate(lines):
        html, fs = (l if isinstance(l, tuple) else (l, None))
        stk = f'<i class="§stilt"><i class="§stk" id="§{tid}-s"></i></i>' if i == len(lines) - 1 else ""
        st = f' style="font-size:{fs}px"' if fs else ""
        out.append(f'<span class="§tline" id="§{tid}-{i}"{st}>{html}{stk}</span>')
    return f'<div class="§title" id="§{tid}" style="top:{top}px;font-size:{size}px;{extra}">' + "<br>".join(out) + "</div>"


def person(pid, x, y, w=160):
    h = w * 1.5
    return (f'<div id="§{pid}-glow" class="§glow" style="left:{x + w / 2 - 210:.0f}px;top:{y + h / 2 - 230:.0f}px"></div>'
            f'<div id="§{pid}" class="§person" style="left:{x}px;top:{y}px;width:{w}px;height:{h:.0f}px">'
            f'<svg viewBox="0 0 200 300" class="§pl §pgrey">{PERSON}</svg>'
            f'<svg viewBox="0 0 200 300" class="§pl §pwhite" id="§{pid}-w">{PERSON}</svg>'
            f'<svg viewBox="0 0 200 300" class="§pl §porange" id="§{pid}-o">{PERSON}</svg></div>')


def car(cid, x, y, w, color="⟦TEXT⟧", sw=9):
    h = w * 170 / 410
    return (f'<div id="§{cid}" class="§car" style="left:{x}px;top:{y}px;width:{w}px;height:{h:.0f}px">'
            f'<svg viewBox="0 0 410 170" style="stroke:{color};stroke-width:{sw}">{CAR_SIDE}</svg></div>')


def stage(car2=False, extra=""):
    s = '<div class="§floor"></div>'
    if car2:
        s += car("car2", 610, 868, 300, "⟦MUTED⟧", 10)
    s += person("pa", 90, 795, 190) + person("pb", 750, 795, 190)
    s += car("car", 300, 898, 440)
    return s + extra


# ---------------------------------------------------------------------------------------------------------------------
# the 8 scenes: (css, stage html [moves with the camera], hud html [titles, cards], js, halo position)



PHOTO_CSS = """
    .§photo { position: absolute; border: ⟦PHOTO_BORDER⟧ solid ⟦LINE⟧; border-radius: 8px; overflow: hidden; box-shadow: 0 30px 70px rgba(0,0,0,0.6); }
    .§photo img { position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover; filter: saturate(0.72) contrast(1.04); }
"""
TOT_CSS = """
    #§tot { position: absolute; right: ⟦TOT_RIGHT⟧; top: ⟦TOT_TOP⟧; text-align: right; transform-origin: 100% 50%; }
    .§totl { font: 600 24px/1 ⟦FU⟧, sans-serif; color: ⟦MUTED⟧; letter-spacing: 0.16em; }
    .§totv { font: ⟦TOT_SIZE⟧ ⟦FT⟧, sans-serif; color: ⟦NUM⟧; margin-top: 4px; border-top: ⟦TOT_RULE⟧; padding-top: ⟦TOT_PAD⟧; }
    .§chip { position: absolute; padding: 6px 24px; border-radius: 30px; background: ⟦CHIP_BG⟧; color: #0A0A0A; border: ⟦CHIP_BORDER⟧; font: 50px/1.2 ⟦FT⟧, sans-serif;
      opacity: 0; white-space: nowrap; }
    .§chips { display: block; font: 600 24px/1 ⟦FU⟧, sans-serif; letter-spacing: 0.04em; text-align: center; margin-top: -2px; padding-bottom: 6px; }
"""
TOT_JS = """
      function totInit(v) { odo("totv", 0, 0.01, { from: v, spinLow: false }); }
      // a cost chip pops, flies into the TOTAL counter, the counter rolls up
      function bump(chip, t, to) {
        var el = $(chip), dx = 900 - (el.offsetLeft + el.offsetWidth / 2), dy = 280 - (el.offsetTop + el.offsetHeight / 2);
        pre(chip, { opacity: 0, scale: 0.5, x: 0, y: 0 });
        go(chip, { opacity: 1, scale: 1 }, t, 0.25, "back.out(2)");
        go(chip, { x: dx, y: dy, opacity: 0, scale: 0.5 }, t + 0.75, 0.42, "power3.in");
        odo("totv", t + 1.1, 0.8, { to: to });
        init("tot", { scale: 1 }); go("tot", { scale: 1.14 }, t + 1.1, 0.12); go("tot", { scale: 1 }, t + 1.22, 0.35);
      }
"""


def total(v):
    return f'<div id="§tot"><div class="§totl">TOTAL</div><div class="§totv">{odo("totv", v)}</div></div>'


def chip(cid, x, y, amount, label=""):
    lab = f'<span class="§chips">{label}</span>' if label else ""
    return f'<div id="§{cid}" class="§chip" style="left:{x}px;top:{y}px">{amount}{lab}</div>'


TRUCK = ('<path d="M440 196 L440 74 Q440 62 452 62 L522 62 L560 112 L588 122 L588 196 Z"/><path d="M456 78 L514 78 L544 114 L456 114 Z"/>'
         '<path d="M30 160 L440 160 L440 182 L30 182 Z"/><circle cx="110" cy="200" r="24"/><circle cx="370" cy="200" r="24"/>'
         '<circle cx="520" cy="200" r="24"/><g transform="translate(60 20) scale(0.86)">' + CAR_SIDE + '</g>')
ENGINE = ('<path class="§eb" d="M160 230 L440 230 L410 380 L190 380 Z"/>'
          '<path class="§eb" d="M168 236 L84 112 L190 62 L280 206 Z"/><path class="§eb" d="M432 236 L516 112 L410 62 L320 206 Z"/>'
          '<path id="§hl" class="§head" d="M84 112 L190 62 L176 32 L66 84 Z"/><path id="§hr" class="§head" d="M516 112 L410 62 L424 32 L534 84 Z"/>'
          '<path class="§eb" d="M262 150 L338 150 L338 214 L262 214 Z"/><path class="§eb" d="M240 280 L360 280 M240 320 L360 320"/>')
DISTRI = ('<g id="§distri" class="§dist"><circle cx="230" cy="330" r="30"/><circle cx="370" cy="330" r="30"/><circle cx="300" cy="402" r="34"/>'
          '<path id="§belt" d="M230 298 L370 298 A32 32 0 0 1 400 340 L328 430 A36 36 0 0 1 272 430 L200 340 A32 32 0 0 1 230 298 Z"/></g>')
MAG = '<circle cx="64" cy="64" r="44" stroke-width="12"/><path d="M98 98 L144 144" stroke-width="18"/>'


MEDIA_CSS = """
    .§burst { position: absolute; overflow: hidden; }
    .§burst img { position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0; filter: saturate(0.72) contrast(1.04); }
    .§sprite { position: absolute; border: ⟦PHOTO_BORDER⟧ solid ⟦LINE⟧; border-radius: 8px; background-repeat: no-repeat; background-size: 600% 600%;
      box-shadow: 0 30px 70px rgba(0,0,0,0.6); filter: saturate(0.72); }
"""
MEDIA_JS = """
      // photo burst: hard cuts from one photo to the next (each shown from times[k])
      function burst(id, times, fade) {
        var imgs = $(id).querySelectorAll("img");
        for (var k = 0; k < imgs.length && k < times.length; k++) {
          tl.set(imgs[k], { opacity: 1 }, Math.max(0, times[k]));
          if (k > 0) tl.set(imgs[k - 1], { opacity: 0 }, Math.max(0, times[k]) + 0.001);
        }
      }
      // video as a sprite sheet (cols x rows frames, 12 fps), played from t for dur seconds, holding its last frame
      function sprite(id, t, dur, n, cols, fps) {
        var el = $(id), rows = Math.ceil(n / cols), step = 1 / (fps || 12), f = 0;
        for (var x = 0; x * step < dur; x++) {
          var k = Math.min(f, n - 1), cx = k % cols, cy = Math.floor(k / cols);
          tl.set(el, { backgroundPosition: (cx * 100 / (cols - 1)) + "% " + (cy * 100 / (rows - 1)) + "%" }, t + x * step);
          f++;
        }
      }
"""
ITEMS = ["POMPE À EAU", "DISTRIBUTION", "EMBRAYAGE", "JOINTS", "VIDANGE HUILE", "CALORSTAT", "DURITES", "SUPPORT MOTEUR"]
DOC = '<svg viewBox="0 0 40 48" class="§idoc"><path d="M6 3 L26 3 L35 12 L35 45 L6 45 Z M26 3 L26 12 L35 12"/></svg>'


TAG = ('<svg id="§tag" viewBox="0 0 220 120" style="position:absolute;left:640px;top:690px;width:220px;height:120px;overflow:visible">'
       '<path d="M10 60 L50 10 L210 10 L210 110 L50 110 Z" fill="#0A0A0A" stroke="⟦LINE⟧" stroke-width="6" stroke-linejoin="round"/>'
       '<circle cx="48" cy="60" r="10" fill="none" stroke="⟦LINE⟧" stroke-width="5"/>'
       '<text x="132" y="84" text-anchor="middle" font-family="Fujecka Titre" font-size="70" fill="⟦TEXT⟧">€</text></svg>')
BIG_CSS = """
    .§big { position: absolute; left: 40px; width: 1000px; text-align: center; font: 150px/1.02 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;
      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }
    .§strk { position: relative; display: inline-block; }
    .§strk i { position: absolute; left: -4%; right: -4%; top: 46%; height: 0.11em; background: ⟦LINE⟧; border-radius: 999px;
      transform-origin: 0 50%; transform: scaleX(0); display: block; }
"""


STAMP_CSS = """
    .§stamp { position: absolute; padding: 14px 30px; border: 6px solid ⟦LINE⟧; border-radius: 10px; background: rgba(10,10,10,0.88);
      font: 64px/1.05 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; white-space: nowrap; opacity: 0; }
"""

COL_CSS = """
    .§cmp { position: absolute; top: 620px; width: 460px; height: 580px; border-radius: 24px; background: #121212; border: 2px solid #2e2e2e; }
    .§cmp.§right { border: 4px solid ⟦LINE⟧; }
    .§ch { position: absolute; left: 30px; top: 34px; width: 400px; font: 40px/1.1 ⟦FU⟧, sans-serif; color: ⟦MUTED⟧; letter-spacing: 0.04em; }
    .§cr { position: absolute; left: 30px; width: 400px; height: 3px; background: ⟦LINE⟧; top: 140px; }
    .§cv2 { position: absolute; left: 30px; top: 200px; width: 400px; font: 92px/1.05 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; }
"""


# ---- real images full frame: every scene runs on Guillaume's photos and driving footage, cut every 1 to 2 s
BG_CSS = """
    .§bg { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; overflow: hidden; opacity: 0; }
    .§bg img, .§bg .§spr { position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover; filter: saturate(0.85) brightness(0.62) contrast(1.06); }
    .§spr { background-repeat: no-repeat; background-size: 800% 600%; }
    .§veil { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; pointer-events: none;
      background: linear-gradient(rgba(10,10,10,0.82) 0%, rgba(10,10,10,0.35) 30%, rgba(10,10,10,0.1) 48%, rgba(10,10,10,0.55) 64%, rgba(10,10,10,0.9) 82%, #0A0A0A 100%); }
"""
BG_JS = """
      // cut to a full-frame photo at t (hard cut), with a slow push-in until the next cut
      var BGS = [];
      function bgcut(id, t, dur, z0, z1, ox) {
        tl.set($(id), { opacity: 1 }, Math.max(0, t));
        BGS.forEach(function (b) { if (b[0] !== id && b[1] < t) tl.set($(b[0]), { opacity: 0 }, Math.max(0, t) + 0.001); });
        BGS.push([id, t]);
        tl.fromTo($(id), { scale: z0 || 1.0, x: 0 }, { scale: z1 || 1.12, x: ox || 0, duration: dur, ease: "none", immediateRender: t <= 0 }, Math.max(0, t));
      }
"""


def bgs(items):
    """items: [(id, image file, object-position)]; a file starting with sp- is a sprite sheet (video)"""
    out = ""
    for i, src, pos in items:
        if src.startswith("sp-"):
            out += f'<div id="§{i}" class="§bg"><div class="§spr" id="§{i}s" style="background-image:url(assets/img/{src})"></div></div>'
        else:
            out += f'<div id="§{i}" class="§bg"><img src="assets/img/{src}" style="object-position:{pos}"></div>'
    return out + '<div class="§veil"></div>'


def scene_01():
    css = BG_CSS + MEDIA_CSS + BIG_CSS + """
    #§h2 { opacity: 0; }
    #§rest { position: absolute; left: 0; top: 1100px; width: 1080px; text-align: center; font: 64px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0;
      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }
    #§arrow { position: absolute; left: 500px; top: 1180px; width: 80px; height: 70px; overflow: visible; fill: none; stroke: ⟦LINE⟧;
      stroke-width: 10; stroke-linecap: round; stroke-linejoin: round; opacity: 0; }
    #§tagw { position: absolute; left: 620px; top: 820px; opacity: 0; }
    """
    st = bgs([("b1", "sp-drive.jpg", ""), ("b2", "golf.jpg", "45% 50%"), ("b3", "20140606_174216.jpg", "50% 50%")])
    hud = ('<div id="§h1" class="§big" style="top:290px">VENDRE DES<br>VOITURES</div>'
           '<div id="§h2" class="§big" style="top:290px;font-size:132px">SANS JAMAIS<br>LES <span class="§strk">ACHETER<i id="§sk"></i></span> ?</div>'
           '<div id="§tagw">' + TAG.replace('left:640px;top:690px;', 'left:0;top:0;') + '</div>'
           '<div id="§rest">RESTE JUSQU’AU BOUT</div><svg id="§arrow" viewBox="0 0 80 70"><path d="M40 4 L40 62 M12 36 L40 64 L68 36"/></svg>')
    js = MEDIA_JS + BG_JS + """
      // frame 0: on the road (real footage), the text already there and moving
      var c = at("sans") - 0.04;
      bgcut("b1", 0, c, 1.08, 1.0); sprite("b1s", 0, c, 48, 8, 12);
      tl.fromTo($("h1"), { scale: 1.12 }, { scale: 1, duration: 0.5, ease: "expo.out", immediateRender: true }, 0);
      // hard cut: a car for sale, its price tag; « acheter » struck through
      tl.set($("h1"), { opacity: 0 }, c); tl.set($("h2"), { opacity: 1 }, c);
      tl.fromTo($("h2"), { scale: 1.1 }, { scale: 1, duration: 0.25, ease: "expo.out", immediateRender: false }, c);
      bgcut("b2", c, at("reste") - c, 1.15, 1.0);
      pre("tagw", { opacity: 0, rotation: -20, scale: 0.6 }); go("tagw", { opacity: 1, rotation: 6, scale: 1 }, c + 0.1, 0.3, "back.out(2)");
      tl.fromTo($("sk"), { scaleX: 0 }, { scaleX: 1, duration: 0.25, ease: "power3.out", immediateRender: false }, at("acheter") + 0.25);
      shake("shk", at("acheter") + 0.3, 8);
      // « reste jusqu'au bout »
      go("tagw", { opacity: 0 }, at("reste") - 0.05, 0.1);
      bgcut("b3", at("reste") - 0.05, DUR - at("reste") + 0.1, 1.0, 1.15, -40);
      pre("rest", { opacity: 0, y: 20 }); go("rest", { opacity: 1, y: 0 }, at("reste") - 0.05, 0.2);
      pre("arrow", { opacity: 0, y: -20 }); go("arrow", { opacity: 1, y: 0 }, at("bout"), 0.25, "back.out(2)");
      tl.fromTo($("arrow"), { y: 0 }, { y: 16, duration: 0.3, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }, at("bout") + 0.3);
    """
    sfx = [("impact-bass-1", None, 0, 0.0, .26), ("pop", "sans", 1, -.06, .2)]
    return css, st, hud, js, (540, 900), sfx


def scene_02():
    css = BG_CSS + """
    #§y { position: absolute; left: 0; top: 640px; width: 1080px; text-align: center; font: 250px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0;
      text-shadow: 0 8px 40px rgba(0,0,0,0.7); }
    #§mbox { position: absolute; left: 190px; top: 930px; width: 700px; height: 240px; border: 3px solid ⟦LINE⟧; border-radius: 12px; opacity: 0;
      background: rgba(10,10,10,0.6); }
    #§m { position: absolute; left: 0; top: 40px; width: 100%; text-align: center; font: 170px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; }
    """
    st = bgs([("b1", "20140530_170820.jpg", "40% 50%"), ("b2", "20140606_174140.jpg", "50% 50%")])
    hud = (title("t2", ["J’AI COMMENCÉ"], 340, 110)
           + '<div id="§y">' + odo("yy", "2010") + '</div><div id="§mbox"><div id="§m">' + odo("mm", "3 000 €") + '</div></div>')
    js = BG_JS + """
      bgcut("b1", 0, at("3000") - 0.15, 1.15, 1.0, 30);
      slam("t2-0", 0.02, { s: 1.3 }); stroke("t2", at("commencé"));
      pre("y", { opacity: 0, scale: 1.3 }); go("y", { opacity: 1, scale: 1 }, at("2010") - 0.1, 0.2, "expo.out");
      odo("yy", at("2010") - 0.1, 0.5, { from: "1990" });
      // 3 000 €: the counter stops dead
      bgcut("b2", at("3000") - 0.15, DUR - at("3000") + 0.2, 1.2, 1.05);
      pre("mbox", { opacity: 0, y: 40 }); go("mbox", { opacity: 1, y: 0 }, at("3000") - 0.15, 0.2, "expo.out");
      odo("mm", at("3000") - 0.1, 0.45, { from: "0 000" });
      shake("shk", at("3000") + 0.38, 9);
    """
    return css, st, hud, js, (540, 900), []


def scene_03():
    css = BG_CSS + STAMP_CSS + """
    #§pk { position: absolute; left: 60px; top: 700px; width: 330px; height: 230px; border-radius: 22px; background: rgba(10,10,10,0.78); border: 2px solid ⟦LINE⟧; opacity: 0; }
    .§lab { position: absolute; left: 0; top: 28px; width: 100%; text-align: center; font: 30px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; letter-spacing: 0.1em; }
    .§val { position: absolute; left: 0; top: 96px; width: 100%; text-align: center; font: 84px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; }
    #§pk0 { opacity: 0; }
    #§cv { position: absolute; left: 470px; top: 700px; width: 550px; height: 230px; border-radius: 22px; background: rgba(10,10,10,0.78); border: 2px solid ⟦LINE⟧; text-align: center; opacity: 0; }
    #§cvl { margin-top: 28px; font: 30px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; letter-spacing: 0.1em; }
    #§cvv { margin-top: 20px; font: 96px/1.1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; }
    .§coin { position: absolute; width: 26px; height: 26px; border-radius: 50%; background: ⟦LINE⟧; opacity: 0; }
    """
    coins = "".join(f'<i class="§coin" id="§co{k}" style="left:390px;top:{800 + (k % 3) * 18}px"></i>' for k in range(6))
    st = bgs([("b1", "parc4.jpg", "50% 50%"), ("b2", "parc3.jpg", "60% 50%"), ("b3", "parc2.jpg", "35% 50%"),
              ("b4", "moteur.jpg", "55% 50%"), ("b5", "parc1.jpg", "30% 50%")]) + coins
    hud = (title("t3", [("CE QUE FONT LA PLUPART :", 64), "ACHETER POUR REVENDRE"], 320, 92)
           + '<div id="§pk"><div class="§lab">TA POCHE</div><div class="§val" id="§pk1">13 000 €</div><div class="§val" id="§pk0">0 €</div></div>'
           + '<div id="§cv"><div id="§cvl">DANS LA VOITURE</div><div id="§cvv">' + odo("cvo", "13 000 €") + '</div></div>'
           + '<div id="§s1" class="§stamp" style="left:150px;top:1030px;transform:rotate(-6deg)">PANNE : POUR TOI</div>'
           + '<div id="§s2" class="§stamp" style="left:240px;top:1130px;transform:rotate(4deg)">INVENDUE : POUR TOI</div>')
    js = BG_JS + """
      var t1 = at("voiture") - 0.1, t2 = at("dorment") - 0.1, t3 = at("panne") - 0.1, t4 = at("vend") - 0.15;
      bgcut("b1", 0, t1, 1.0, 1.12, -30);
      slam("t3-0", 0.02); slam("t3-1", at("achètent") - 0.05); stroke("t3", at("revendre"));
      bgcut("b2", t1, t2 - t1, 1.15, 1.0);
      pre("pk", { opacity: 0, x: -60 }); go("pk", { opacity: 1, x: 0 }, at("13000") - 0.1, 0.3, "expo.out");
      // the money goes from your pocket into the car
      var d0 = at("13000", 2) - 0.1, dd = 1.1;
      pre("cv", { opacity: 0 }); go("cv", { opacity: 1 }, d0, 0.2);
      odo("cvo", d0, dd, { from: "00 000" });
      for (var k = 0; k < 6; k++) {
        tl.fromTo($("co" + k), { opacity: 0, x: 0, y: 0 }, { opacity: 1, x: 220, y: 0, duration: 0.4, ease: "power2.in", immediateRender: false }, d0 + k * 0.15);
        tl.set($("co" + k), { opacity: 0 }, d0 + k * 0.15 + 0.41);
      }
      tl.set($("pk1"), { opacity: 0 }, d0 + dd); tl.set($("pk0"), { opacity: 1 }, d0 + dd);
      // it sleeps: the stock, rows of cars
      bgcut("b3", t2, t3 - t2, 1.0, 1.1, 40);
      go("pk", { opacity: 0 }, t3, 0.15); go("cv", { opacity: 0 }, t3, 0.15); go("t3", { opacity: 0 }, t3, 0.15);
      // it breaks down: for you (the engine out, in the garage)
      bgcut("b4", t3, t4 - t3, 1.2, 1.0);
      pre("s1", { opacity: 0, scale: 1.8 }); go("s1", { opacity: 1, scale: 1 }, at("toi", 2) - 0.12, 0.14, "expo.in");
      shake("shk", at("toi", 2) + 0.02, 12);
      // it does not sell: for you
      bgcut("b5", t4, DUR - t4 + 0.1, 1.0, 1.15);
      pre("s2", { opacity: 0, scale: 1.8 }); go("s2", { opacity: 1, scale: 1 }, at("toi", 3) - 0.12, 0.14, "expo.in");
      shake("shk", at("toi", 3) + 0.02, 12);
    """
    sfx = [("impact-bass-2", "toi", 2, 0, .3), ("impact-bass-2", "toi", 3, 0, .3)]
    return css, st, hud, js, (540, 900), sfx


def scene_04():
    css = BG_CSS + """
    #§cv { position: absolute; left: 560px; top: 1010px; width: 440px; height: 190px; border-radius: 22px; background: rgba(10,10,10,0.78); border: 2px solid ⟦LINE⟧; text-align: center; opacity: 0; }
    #§cvl { margin-top: 24px; font: 30px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; letter-spacing: 0.1em; }
    #§cvv { margin-top: 14px; font: 96px/1.1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; }
    #§own { position: absolute; left: 80px; top: 1060px; padding: 14px 26px; border: 2px solid ⟦LINE⟧; border-radius: 10px; background: rgba(10,10,10,0.78);
      font: 44px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }
    .§step { position: absolute; left: 90px; width: 900px; height: 100px; border-radius: 18px; background: rgba(10,10,10,0.82); border: 2px solid #2e2e2e; opacity: 0; }
    .§step.§on { border-color: ⟦LINE⟧; }
    .§sn { position: absolute; left: 24px; top: 16px; width: 68px; height: 68px; border-radius: 50%; background: ⟦CHIP_BG⟧; color: #0A0A0A; font: 48px/68px ⟦FT⟧, sans-serif; text-align: center; }
    .§stx { position: absolute; left: 120px; top: 0; height: 100px; font: 54px/100px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; }
    """
    steps = ["ESTIMER", "ANNONCER", "TROUVER L’ACHETEUR", "PAYÉ À LA VENTE"]
    st = bgs([("b1", "x4.jpg", "55% 50%"), ("b2", "fiat.jpg", "50% 50%"), ("b3", "jag-11.jpg", "50% 50%"), ("b4", "jag-01.jpg", "50% 50%"),
              ("b5", "20140606_174128.jpg", "50% 50%"), ("b6", "mustang.jpg", "45% 50%")])
    hud = (title("t4", [("L’AUTRE FAÇON :", 64), "VENDRE SANS ACHETER"], 320, 92)
           + '<div id="§cv"><div id="§cvl">DANS LA VOITURE</div><div id="§cvv">0 €</div></div><div id="§own">SA VOITURE</div>'
           + "".join(f'<div id="§st{k}" class="§step" style="top:{660 + k * 130}px"><div class="§sn">{k + 1}</div><div class="§stx">{t}</div></div>'
                     for k, t in enumerate(steps)))
    js = BG_JS + """
      var cues = [at("l'estimes"), at("l'annonce"), at("l'acheteur"), at("payé")];
      bgcut("b1", 0, at("voiture") - 0.1, 1.0, 1.12, -30);
      slam("t4-0", 0.02); slam("t4-1", at("vends") - 0.05); stroke("t4", at("acheter"));
      // the owner's car, nothing of yours in it
      bgcut("b2", at("voiture") - 0.1, cues[0] - at("voiture"), 1.15, 1.0);
      pre("cv", { opacity: 0, scale: 1.3 }); go("cv", { opacity: 1, scale: 1 }, at("voiture") + 0.3, 0.25, "expo.out");
      pre("own", { opacity: 0, x: -40 }); go("own", { opacity: 1, x: 0 }, at("propriétaire") - 0.15, 0.25, "expo.out");
      go("cv", { opacity: 0 }, cues[0] - 0.2, 0.15); go("own", { opacity: 0 }, cues[0] - 0.2, 0.15); go("t4", { opacity: 0.0 }, cues[0] - 0.2, 0.15);
      // four steps, one photo each
      ["b3", "b4", "b5", "b6"].forEach(function (b, k) {
        var e = k < 3 ? cues[k + 1] - 0.15 : DUR + 0.1;
        bgcut(b, cues[k] - 0.15, e - cues[k] + 0.15, k % 2 ? 1.0 : 1.15, k % 2 ? 1.15 : 1.0);
      });
      [0, 1, 2, 3].forEach(function (k) {
        pre("st" + k, { opacity: 0, x: -60 }); go("st" + k, { opacity: 1, x: 0 }, cues[k] - 0.15, 0.3, "expo.out");
        $("st" + k).classList.add(P + "on");
        if (k > 0) go("st" + (k - 1), { opacity: 0.55 }, cues[k] - 0.15, 0.25);
      });
    """
    return css, st, hud, js, (540, 900), []


def split_bg():
    return ('<div class="§bg" id="§bl" style="width:540px;opacity:1"><img src="assets/img/parc2.jpg" style="object-position:35% 50%"></div>'
            '<div class="§bg" id="§br" style="left:540px;width:540px;opacity:1"><img src="assets/img/golf.jpg" style="object-position:40% 50%"></div>'
            '<div class="§veil"></div>')


COLS = ('<div id="§L" class="§cmp" style="left:50px"><div class="§ch">ACHETER POUR REVENDRE</div><i class="§cr"></i>'
        '<div id="§lv" class="§cv2">STOCK<br>ET RISQUE</div></div>'
        '<div id="§R" class="§cmp §right" style="left:570px"><div class="§ch">VENDRE SANS ACHETER</div><i class="§cr"></i>'
        '<div id="§rv" class="§cv2">RELATION</div></div>')


COL_CSS2 = COL_CSS.replace("background: #121212; border: 2px solid #2e2e2e;", "background: rgba(10,10,10,0.8); border: 2px solid #2e2e2e;")


def scene_05():
    js = """
      tl.fromTo($("bl"), { scale: 1.12 }, { scale: 1.0, duration: DUR, ease: "none", immediateRender: true }, 0);
      tl.fromTo($("br"), { scale: 1.0, opacity: 0.3 }, { scale: 1.12, opacity: 1, duration: DUR, ease: "none", immediateRender: true }, 0);
      pre("L", { opacity: 0, x: -80 }); go("L", { opacity: 1, x: 0 }, 0.0, 0.3, "expo.out");
      pre("lv", { opacity: 0, scale: 1.3 }); go("lv", { opacity: 1, scale: 1 }, at("stock") - 0.1, 0.2, "expo.out");
      pre("R", { opacity: 0, x: 80 }); go("R", { opacity: 1, x: 0 }, at("toi") - 0.1, 0.3, "expo.out");
      pre("rv", { opacity: 0, scale: 1.3 }); go("rv", { opacity: 1, scale: 1 }, at("relation") - 0.1, 0.2, "expo.out");
      go("L", { opacity: 0.4 }, at("relation"), 0.3);
    """
    sfx = [("whoosh-cinematic", None, 0, 0.0, .2)]
    return BG_CSS + COL_CSS2, split_bg() + COLS, "", js, (540, 900), sfx


def scene_06():
    hud = title("t6", ["UN VRAI MÉTIER"], 330, 116) + title("t6b", ["SANS IMMOBILISER", "TON ARGENT"], 300, 104)
    js = """
      tl.set($("L"), { opacity: 0.4 }, 0);
      tl.fromTo($("bl"), { opacity: 0.6 }, { opacity: 0.15, duration: 0.6, immediateRender: true }, 0);
      tl.fromTo($("br"), { scale: 1.12 }, { scale: 1.25, duration: DUR, ease: "none", immediateRender: true }, 0);
      slam("t6-0", at("métier") - 0.25, { s: 1.3 }); stroke("t6", at("métier") + 0.1);
      tl.fromTo($("R"), { scale: 1 }, { scale: 1.05, duration: 0.4, ease: "power2.out", immediateRender: false }, at("démarre") - 0.1);
      go("t6", { opacity: 0, y: -30 }, at("immobiliser") - 0.2, 0.12, "power2.in");
      slam("t6b-0", at("immobiliser") - 0.15); slam("t6b-1", at("argent") - 0.1); stroke("t6b", at("argent") + 0.1);
      go("L", { opacity: 0.15 }, at("argent"), 0.3);
    """
    return BG_CSS + COL_CSS2, split_bg() + COLS, hud, js, (540, 900), []


def scene_07():
    css = """
    #§me { position: absolute; left: 70px; top: 640px; width: 940px; height: 1240px; opacity: 0; }
    #§me img { position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: contain; object-position: 50% 100%; filter: saturate(0.8) contrast(1.03); }
    #§id { position: absolute; left: 0; top: 330px; width: 1080px; text-align: center; opacity: 0; }
    #§nm { font: 104px/1.05 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; }
    #§rl { width: 520px; height: 4px; margin: 26px auto 22px; background: ⟦LINE⟧; transform-origin: 50% 50%; }
    #§ro { font: 46px/1.15 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; letter-spacing: 0.04em; opacity: 0; }
    """
    st = '<div id="§me"><img src="assets/img/guillaume-forge.png"></div>'
    hud = '<div id="§id"><div id="§nm">GUILLAUME HERBIN</div><div id="§rl"></div><div id="§ro">FONDATEUR DU PROGRAMME FORGE</div></div>'
    js = """
      pre("me", { opacity: 0, y: 60 }); go("me", { opacity: 1, y: 0 }, 0.0, 0.4, "expo.out");
      pre("id", { opacity: 0 }); go("id", { opacity: 1 }, at("guillaumeherbin") - 0.1, 0.2);
      tl.fromTo($("rl"), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, at("guillaumeherbin") + 0.2);
      tl.fromTo($("ro"), { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, at("fondateur") - 0.1);
      init("me", { opacity: 1, y: 0, scale: 1 }); go("me", { scale: 1.05 }, at("fondateur"), 1.2, "none");
    """
    return css, st, hud, js, (540, 700), []


def scene_08():
    shutil.copy(charte.logo_path("logo_dark"), "assets/img/charte-logo.svg")
    css = """
    #§logo { position: absolute; left: 240px; top: 480px; width: 600px; opacity: 0; }
    #§sub { position: absolute; left: 0; top: 820px; width: 1080px; text-align: center; font: 130px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }
    #§srl { position: absolute; left: 340px; top: 980px; width: 400px; height: 4px; background: ⟦LINE⟧; transform-origin: 50% 50%; transform: scaleX(0); }
    #§kit { position: absolute; left: 0; top: 1020px; width: 1080px; text-align: center; font: 44px/1.2 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; letter-spacing: 0.04em; opacity: 0; }
    """
    hud = ('<img id="§logo" src="assets/img/charte-logo.svg">'
           '<div id="§sub">ABONNE-TOI</div><i id="§srl"></i><div id="§kit">' + charte.C["end_line"].rstrip(".") + '</div>')
    js = """
      pre("logo", { opacity: 0, scale: 1.1 }); go("logo", { opacity: 1, scale: 1 }, 0.0, 0.35, "expo.out");
      pre("kit", { opacity: 0 }); go("kit", { opacity: 1 }, at("métier") - 0.1, 0.3);
      slam("sub", at("abonne-toi") - 0.05, { s: 1.3 });
      tl.fromTo($("srl"), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, at("abonne-toi") + 0.15);
    """
    sfx = [("whoosh-cinematic", None, 0, 0.0, .2)]
    return css, "", hud, js, (540, 800), sfx


# ---- generic FORGE scene (forge/gen_scene.py, appended to the build.py of each series-1 reel by forge/make_reel.py)
# A scene = real photos full frame, hard cut at each cue, slow push-in; texts appear on cues and replace each other
# within a slot. sp["shots"] = [(image, cue or None, object-position)]; sp["items"] = [(kind, text, cue, top, size, slot)]
# kinds: title (lines separated by |), big, kick, stamp, src. A cue is "word" or ("word", n), the norm()-ed token.
GEN_CSS = """
    .§gbig { position: absolute; left: 30px; width: 1020px; text-align: center; font: 170px/1.02 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;
      text-shadow: 0 8px 40px rgba(0,0,0,0.7); opacity: 0; white-space: nowrap; }
    .§gkick { position: absolute; left: 40px; width: 1000px; text-align: center; font: 58px/1.1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;
      text-shadow: 0 4px 24px rgba(0,0,0,0.8); opacity: 0; }
    .§gst { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }
    .§gst span { display: inline-block; padding: 14px 32px; border: 6px solid ⟦LINE⟧; border-radius: 10px; background: rgba(10,10,10,0.88);
      font: 70px/1.05 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; transform: rotate(-5deg); }
    .§gsrc { position: absolute; left: 40px; width: 1000px; text-align: center; font: 30px/1.2 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0;
      letter-spacing: 0.08em; text-shadow: 0 2px 12px rgba(0,0,0,0.9); }
    .§title { text-shadow: 0 6px 30px rgba(0,0,0,0.75); }
    .§vid { position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover; filter: brightness(0.66) contrast(1.05); }
"""


def _cue(c, off=-0.12):
    if c is None:
        return "0"
    w, n = (c, 1) if isinstance(c, str) else c
    return f'Math.max(0.02, at("{w}", {n}) + ({off}))'


def gen(sp):
    def mk():
        shots, items = sp["shots"], sp.get("items", [])
        # shot start times in scene seconds, from the voice (CUR_W / CUR_DUR set by build() just before mk())
        def tcue(c):
            if c is None:
                return 0.0
            w, n = (c, 1) if isinstance(c, str) else c
            hits = [x[1] for x in CUR_W if x[0] == w]
            if len(hits) < n:
                raise SystemExit(f"gen: shot cue {w} #{n} not in the voice")
            return max(0.02, hits[n - 1] - 0.1)
        T = [tcue(c) for _, c, _ in shots] + [CUR_DUR + 0.1]
        st = ""
        for k, (img, c, pos) in enumerate(shots):
            if "." not in img and os.path.exists(f"assets/vid/{img}.mp4") and not os.environ.get("NOVID"):
                ms = pos if isinstance(pos, (int, float)) else 0
                d = round(min(T[k + 1], CUR_DUR) - T[k] + 0.05, 3)
                st += (f'<div id="§g{k}" class="§bg"><video id="§g{k}v" class="clip §vid" src="assets/vid/{img}.mp4" muted playsinline '
                       f'data-start="{round(T[k], 3)}" data-duration="{d}" data-media-start="{ms}" data-track-index="{30 + k}"></video></div>')
            else:
                f = img if "." in img else img + ".jpg"
                p_ = pos if isinstance(pos, str) else "50% 50%"
                st += f'<div id="§g{k}" class="§bg"><img src="assets/img/{f}" style="object-position:{p_}"></div>'
        st += '<div class="§veil"></div>'
        hud, js = "", MEDIA_JS + BG_JS + "\n      var SL = {}; function slot(s, id, t) { if (SL[s]) go(SL[s], { opacity: 0 }, t - 0.02, 0.08); SL[s] = id; }\n"
        starts = [_cue(c, -0.1) for _, c, _ in shots]
        for k in range(len(shots)):
            end = starts[k + 1] if k + 1 < len(shots) else "DUR + 0.1"
            z = (1.0, 1.12, -30) if k % 2 == 0 else (1.14, 1.0, 30)
            js += f'      bgcut("g{k}", {starts[k]}, ({end}) - ({starts[k]}), {z[0]}, {z[1]}, {z[2]});\n'
        for i, (kind, text, c, top, size, sl) in enumerate(items):
            iid = f"i{i}"
            t = _cue(c)
            first = c is None
            if kind == "title":
                lines = text.split("|")
                hud += title(iid, lines, top, size)
                js += f'      slot("{sl}", "{iid}", {t});\n'
                for j in range(len(lines)):
                    if first:
                        js += f'      tl.set($("{iid}-{j}"), {{ opacity: 1 }}, 0); tl.fromTo($("{iid}-{j}"), {{ scale: 1.12 }}, {{ scale: 1, duration: 0.45, ease: "expo.out", immediateRender: true }}, 0);\n'
                    else:
                        js += f'      slam("{iid}-{j}", {t} + {j * 0.14});\n'
                js += f'      stroke("{iid}", {t} + {0.2 + 0.14 * len(lines)});\n'
            else:
                cls = {"big": "§gbig", "kick": "§gkick", "stamp": "§gst", "src": "§gsrc"}[kind]
                inner = f"<span>{text}</span>" if kind == "stamp" else text
                fs = f"font-size:{size}px;" if size and kind != "stamp" else ""
                hud += f'<div id="§{iid}" class="{cls}" style="top:{top}px;{fs}">{inner}</div>'
                js += f'      slot("{sl}", "{iid}", {t});\n'
                if first:
                    js += f'      tl.set($("{iid}"), {{ opacity: 1 }}, 0); tl.fromTo($("{iid}"), {{ scale: 1.15 }}, {{ scale: 1, duration: 0.45, ease: "expo.out", immediateRender: true }}, 0);\n'
                elif kind in ("big", "stamp"):
                    js += f'      pre("{iid}", {{ opacity: 0, scale: 1.6 }}); go("{iid}", {{ opacity: 1, scale: 1 }}, {t}, 0.16, "expo.in");\n'
                    if kind == "stamp":
                        js += f'      shake("shk", {t} + 0.16, 10);\n'
                else:
                    js += f'      pre("{iid}", {{ opacity: 0, y: 24 }}); go("{iid}", {{ opacity: 1, y: 0 }}, {t}, 0.22, "expo.out");\n'
        sfx = list(sp.get("sfx", []))
        xcss = ""
        if "extra" in sp:   # custom drawn elements of this scene: (css, hud html, js), with § for the frame prefix
            xcss, xhud, xjs = sp["extra"]
            hud += xhud; js += xjs
        return BG_CSS + BIG_CSS + GEN_CSS + xcss, st, hud, js, (540, 900), sfx
    mk.__name__ = "gen_" + sp["id"]
    return mk


GEN_SPECS = [{'id': '01-hook', 'sfx': [('impact-bass-1', None, 0, 0.0, 0.26), ('click', 'heures', 1, -0.05, 0.35), ('impact-bass-2', 'euro', 1, -0.05, 0.26), ('whoosh-short', 'bienvenue', 1, -0.15, 0.3)], 'shots': [('showroom', None, 0), ('achat-concession', 'commerce', 0)], 'items': [('title', 'BIENVENUE DANS|LE COMMERCE AUTO', 'bienvenue', 230, 92, 't')], 'extra': ('\n    #§ground { background: radial-gradient(ellipse 130% 75% at 50% 40%, #3b3229 0%, #221d18 48%, #100e0d 100%) !important; }\n    .§num { position: absolute; left: 0; width: 1080px; text-align: center; font: 220px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n    .§bw { position: absolute; left: 100px; width: 880px; opacity: 0; }\n    .§bh { display: flex; align-items: center; gap: 18px; margin: 0 0 16px 8px; font: 36px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; }\n    .§bh i { display: inline-block; width: 58px; height: 58px; border-radius: 50%; border: 3px solid ⟦TEXT⟧; }\n    .§bh b { font-weight: inherit; padding: 2px 8px; border-radius: 8px; }\n    .§bub { position: relative; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 34px 34px 34px 8px; padding: 30px 38px;\n      font: 56px/1.28 ⟦FU⟧, sans-serif; box-shadow: 0 24px 70px rgba(0,0,0,0.5); overflow: hidden; }\n    .§ch { opacity: 0; }\n    .§hl { border-radius: 8px; padding: 0 4px; }\n    .§sk { position: absolute; left: -20px; right: -20px; top: 50%; height: 12px; margin-top: -6px; background: ⟦LINE⟧;\n      border-radius: 8px; transform-origin: 0 50%; transform: rotate(-3deg) scaleX(0); }\n    .§xt { position: absolute; left: 30px; width: 1020px; text-align: center; font: 92px/1.06 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      opacity: 0; text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§fl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: ⟦TEXT⟧; opacity: 0; pointer-events: none; }\n    .§vu { margin: 14px 12px 0 0; text-align: right; font: 34px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; letter-spacing: 0.04em; }\n    .§bg img, .§vid { filter: saturate(0.9) brightness(0.86) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.6) 0%, rgba(10,10,10,0.22) 28%, rgba(10,10,10,0.18) 55%, rgba(10,10,10,0.5) 74%, rgba(10,10,10,0.82) 100%) !important; }\n    .§ico { position: absolute; left: 470px; width: 140px; height: 140px; overflow: visible; fill: none; stroke-linecap: round;\n      stroke-linejoin: round; stroke-width: 11; opacity: 0; }\n\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n', '<div id="§cream"><i style="left:-180px;top:-160px;width:620px;height:620px"></i><i style="left:760px;top:1380px;width:520px;height:520px"></i></div><svg id="§clk" viewBox="0 0 140 140" style="position:absolute;left:440px;top:300px;width:200px;height:200px;overflow:visible;fill:none;stroke:#0A0A0A;stroke-width:9;stroke-linecap:round;opacity:0"><circle cx="70" cy="70" r="56"/><path id="§hh" d="M70 70 V36"/><path id="§mh" d="M70 70 H100"/></svg><div class="§dk" id="§h" style="top:540px;font-size:300px"><span id="§hv">0</span> H</div><div class="§dk" id="§sem" style="top:860px;font-size:64px">DANS LA SEMAINE</div><div class="§stp" id="§eur" style="top:1010px"><span>0 € GAGNÉ</span></div><i class="§fl" id="§fl"></i>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n\n      creamOn(0, 0);\n      tl.set($("clk"), { opacity: 1 }, 0); tl.fromTo($("clk"), { scale: 0.4, rotation: -30 }, { scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2)", immediateRender: true }, 0);\n      tl.fromTo($("hh"), { rotation: 0 }, { rotation: 720, svgOrigin: "70 70", duration: 1.6, ease: "power2.inOut", immediateRender: true }, 0.1);\n      tl.fromTo($("mh"), { rotation: 0 }, { rotation: 4320, svgOrigin: "70 70", duration: 1.6, ease: "power2.inOut", immediateRender: true }, 0.1);\n      tl.set($("h"), { opacity: 1 }, 0); roll("hv", 0, 40, 0.15, Math.max(0.6, at("heures") - 0.1), null);\n      punch("h", at("heures"), 1.1);\n      pre("sem", { opacity: 0, y: 30 }); go("sem", { opacity: 1, y: 0 }, at("semaine") - 0.1, 0.25, "expo.out");\n      pre("eur", { opacity: 0, scale: 2 }); go("eur", { opacity: 1, scale: 1 }, at("euro") - 0.1, 0.16, "expo.in");\n      shake("eur", at("euro") + 0.06); flash(at("euro") + 0.06);\n      creamOff(at("bienvenue") - 0.05); flash(at("bienvenue") - 0.05);\n      ["clk", "h", "sem", "eur"].forEach(function (id) { tl.fromTo($(id), { opacity: 1 }, { opacity: 0, duration: 0.1, immediateRender: false }, at("bienvenue") - 0.05); });\n')}, {'id': '02-intro', 'sfx': [('whoosh-short', '16', 1, -0.1, 0.28), ('pop', '3', 1, -0.05, 0.3), ('impact-bass-1', 'personne', 1, -0.05, 0.2)], 'shots': [('h-polo', None, '50% 50%'), ('h-fauteuil', 'métier', '50% 50%'), ('h-couloir', 'personne', '50% 50%'), ('h-karting', 'lancer', '50% 50%')], 'items': [('title', '16 ANS|DE MÉTIER', '16', 230, 110, 't'), ('title', "3 VÉRITÉS|QU'ON NE TE DIT PAS", '3', 230, 96, 't')], 'extra': ('\n    #§ground { background: radial-gradient(ellipse 130% 75% at 50% 40%, #3b3229 0%, #221d18 48%, #100e0d 100%) !important; }\n    .§num { position: absolute; left: 0; width: 1080px; text-align: center; font: 220px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n    .§bw { position: absolute; left: 100px; width: 880px; opacity: 0; }\n    .§bh { display: flex; align-items: center; gap: 18px; margin: 0 0 16px 8px; font: 36px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; }\n    .§bh i { display: inline-block; width: 58px; height: 58px; border-radius: 50%; border: 3px solid ⟦TEXT⟧; }\n    .§bh b { font-weight: inherit; padding: 2px 8px; border-radius: 8px; }\n    .§bub { position: relative; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 34px 34px 34px 8px; padding: 30px 38px;\n      font: 56px/1.28 ⟦FU⟧, sans-serif; box-shadow: 0 24px 70px rgba(0,0,0,0.5); overflow: hidden; }\n    .§ch { opacity: 0; }\n    .§hl { border-radius: 8px; padding: 0 4px; }\n    .§sk { position: absolute; left: -20px; right: -20px; top: 50%; height: 12px; margin-top: -6px; background: ⟦LINE⟧;\n      border-radius: 8px; transform-origin: 0 50%; transform: rotate(-3deg) scaleX(0); }\n    .§xt { position: absolute; left: 30px; width: 1020px; text-align: center; font: 92px/1.06 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      opacity: 0; text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§fl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: ⟦TEXT⟧; opacity: 0; pointer-events: none; }\n    .§vu { margin: 14px 12px 0 0; text-align: right; font: 34px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; letter-spacing: 0.04em; }\n    .§bg img, .§vid { filter: saturate(0.9) brightness(0.86) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.6) 0%, rgba(10,10,10,0.22) 28%, rgba(10,10,10,0.18) 55%, rgba(10,10,10,0.5) 74%, rgba(10,10,10,0.82) 100%) !important; }\n    .§ico { position: absolute; left: 470px; width: 140px; height: 140px; overflow: visible; fill: none; stroke-linecap: round;\n      stroke-linejoin: round; stroke-width: 11; opacity: 0; }\n\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n', '<i class="§fl" id="§fl"></i>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      flash(at("3") - 0.05);\n')}, {'id': '03-rien', 'sfx': [('whoosh-short', 'première', 1, -0.15, 0.3), ('click', 'photos', 1, 0.15, 0.35), ('click', "l'annonce", 1, 0.15, 0.35), ('click', 'acheteur', 1, 0.15, 0.35), ('impact-bass-2', 'garder', 1, -0.05, 0.26)], 'shots': [('photo-rouge', None, 0), ('photo-tel', 'photos', 0), ('annonces-tel', "l'annonce", 0), ('echange-cles', 'acheteur', 0), ('hesite', 'moment', 0), ('cle-main', 'garder', 0)], 'items': [('title', 'TRAVAILLER|POUR RIEN', 'rien', 380, 92, 't')], 'extra': ('\n    #§ground { background: radial-gradient(ellipse 130% 75% at 50% 40%, #3b3229 0%, #221d18 48%, #100e0d 100%) !important; }\n    .§num { position: absolute; left: 0; width: 1080px; text-align: center; font: 220px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n    .§bw { position: absolute; left: 100px; width: 880px; opacity: 0; }\n    .§bh { display: flex; align-items: center; gap: 18px; margin: 0 0 16px 8px; font: 36px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; }\n    .§bh i { display: inline-block; width: 58px; height: 58px; border-radius: 50%; border: 3px solid ⟦TEXT⟧; }\n    .§bh b { font-weight: inherit; padding: 2px 8px; border-radius: 8px; }\n    .§bub { position: relative; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 34px 34px 34px 8px; padding: 30px 38px;\n      font: 56px/1.28 ⟦FU⟧, sans-serif; box-shadow: 0 24px 70px rgba(0,0,0,0.5); overflow: hidden; }\n    .§ch { opacity: 0; }\n    .§hl { border-radius: 8px; padding: 0 4px; }\n    .§sk { position: absolute; left: -20px; right: -20px; top: 50%; height: 12px; margin-top: -6px; background: ⟦LINE⟧;\n      border-radius: 8px; transform-origin: 0 50%; transform: rotate(-3deg) scaleX(0); }\n    .§xt { position: absolute; left: 30px; width: 1020px; text-align: center; font: 92px/1.06 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      opacity: 0; text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§fl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: ⟦TEXT⟧; opacity: 0; pointer-events: none; }\n    .§vu { margin: 14px 12px 0 0; text-align: right; font: 34px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; letter-spacing: 0.04em; }\n    .§bg img, .§vid { filter: saturate(0.9) brightness(0.86) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.6) 0%, rgba(10,10,10,0.22) 28%, rgba(10,10,10,0.18) 55%, rgba(10,10,10,0.5) 74%, rgba(10,10,10,0.82) 100%) !important; }\n    .§ico { position: absolute; left: 470px; width: 140px; height: 140px; overflow: visible; fill: none; stroke-linecap: round;\n      stroke-linejoin: round; stroke-width: 11; opacity: 0; }\n\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n', '<i class="§fl" id="§fl"></i><div class="§cnt" id="§cnt">1/3</div><div class="§trk"><i id="§bar" style="transform:scaleX(0.0)"></i></div><div class="§row" id="§r0" style="top:620px"><svg class="§ri" viewBox="0 0 140 140"><circle cx="58" cy="58" r="36"/><path d="M84 84 L122 122"/></svg><b>PHOTOS</b><div class="§bx"><i id="§f0"></i><svg id="§t0" viewBox="0 0 54 54"><path d="M8 28 L22 42 L46 12"/></svg></div></div><div class="§row" id="§r1" style="top:760px"><svg class="§ri" viewBox="0 0 140 140"><path d="M36 16 H86 L110 40 V126 H36 Z M86 16 V40 H110 M54 66 H92 M54 86 H92 M54 106 H78"/></svg><b>ANNONCE</b><div class="§bx"><i id="§f1"></i><svg id="§t1" viewBox="0 0 54 54"><path d="M8 28 L22 42 L46 12"/></svg></div></div><div class="§row" id="§r2" style="top:900px"><svg class="§ri" viewBox="0 0 140 140"><circle cx="40" cy="70" r="26"/><path d="M66 70 H126 M106 70 V92 M120 70 V88"/></svg><b>ACHETEUR TROUVÉ</b><div class="§bx"><i id="§f2"></i><svg id="§t2" viewBox="0 0 54 54"><path d="M8 28 L22 42 L46 12"/></svg></div></div><div class="§stp" id="§ann" style="top:760px"><span>ANNULÉE</span></div>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      bar(1, at("première") - 0.1);\n      punch("cnt", at("première"), 1.35);\n      popIn("r0", at("photos") - 0.12, 0.7);\n      pre("f0", { opacity: 0 }); go("f0", { opacity: 1 }, at("photos") + 0.15, 0.12);\n      pre("t0", { opacity: 0, scale: 0.4 }); go("t0", { opacity: 1, scale: 1 }, at("photos") + 0.17, 0.22, "back.out(3)");\n      popIn("r1", at("l\'annonce") - 0.12, 0.7);\n      pre("f1", { opacity: 0 }); go("f1", { opacity: 1 }, at("l\'annonce") + 0.15, 0.12);\n      pre("t1", { opacity: 0, scale: 0.4 }); go("t1", { opacity: 1, scale: 1 }, at("l\'annonce") + 0.17, 0.22, "back.out(3)");\n      popIn("r2", at("acheteur") - 0.12, 0.7);\n      pre("f2", { opacity: 0 }); go("f2", { opacity: 1 }, at("acheteur") + 0.15, 0.12);\n      pre("t2", { opacity: 0, scale: 0.4 }); go("t2", { opacity: 1, scale: 1 }, at("acheteur") + 0.17, 0.22, "back.out(3)");\n\n      pre("ann", { opacity: 0, scale: 2.2 }); go("ann", { opacity: 1, scale: 1 }, at("garder") - 0.08, 0.16, "expo.in");\n      flash(at("garder") + 0.08); shake("ann", at("garder") + 0.1);\n      for (var i = 0; i < 3; i++) tl.fromTo($("r" + i), { opacity: 1 }, { opacity: 0.35, duration: 0.2, immediateRender: false }, at("garder") + 0.05);\n      hideAt("i0", at("photos") - 0.15);\n')}, {'id': '04-non', 'sfx': [('whoosh-short', 'deuxième', 1, -0.15, 0.3), ('pop', 'chère', 1, -0.1, 0.3), ('pop', 'modèle', 1, -0.1, 0.3), ('pop', 'négocier', 1, -0.1, 0.3), ('impact-bass-1', 'non', 1, -0.05, 0.28)], 'shots': [('contrat', None, 0), ('etiquette', 'chère', '50% 50%'), ('rue-garees', 'modèle', 0), ('homme-tel', 'vendeur', 0), ('calc-voiture', 'parfois', '50% 50%')], 'items': [('title', 'ACCEPTER TOUS|LES MANDATS ?', 'accepter', 380, 92, 't'), ('title', 'ERREUR.', 'erreur', 380, 120, 't')], 'extra': ('\n    #§ground { background: radial-gradient(ellipse 130% 75% at 50% 40%, #3b3229 0%, #221d18 48%, #100e0d 100%) !important; }\n    .§num { position: absolute; left: 0; width: 1080px; text-align: center; font: 220px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n    .§bw { position: absolute; left: 100px; width: 880px; opacity: 0; }\n    .§bh { display: flex; align-items: center; gap: 18px; margin: 0 0 16px 8px; font: 36px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; }\n    .§bh i { display: inline-block; width: 58px; height: 58px; border-radius: 50%; border: 3px solid ⟦TEXT⟧; }\n    .§bh b { font-weight: inherit; padding: 2px 8px; border-radius: 8px; }\n    .§bub { position: relative; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 34px 34px 34px 8px; padding: 30px 38px;\n      font: 56px/1.28 ⟦FU⟧, sans-serif; box-shadow: 0 24px 70px rgba(0,0,0,0.5); overflow: hidden; }\n    .§ch { opacity: 0; }\n    .§hl { border-radius: 8px; padding: 0 4px; }\n    .§sk { position: absolute; left: -20px; right: -20px; top: 50%; height: 12px; margin-top: -6px; background: ⟦LINE⟧;\n      border-radius: 8px; transform-origin: 0 50%; transform: rotate(-3deg) scaleX(0); }\n    .§xt { position: absolute; left: 30px; width: 1020px; text-align: center; font: 92px/1.06 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      opacity: 0; text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§fl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: ⟦TEXT⟧; opacity: 0; pointer-events: none; }\n    .§vu { margin: 14px 12px 0 0; text-align: right; font: 34px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; letter-spacing: 0.04em; }\n    .§bg img, .§vid { filter: saturate(0.9) brightness(0.86) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.6) 0%, rgba(10,10,10,0.22) 28%, rgba(10,10,10,0.18) 55%, rgba(10,10,10,0.5) 74%, rgba(10,10,10,0.82) 100%) !important; }\n    .§ico { position: absolute; left: 470px; width: 140px; height: 140px; overflow: visible; fill: none; stroke-linecap: round;\n      stroke-linejoin: round; stroke-width: 11; opacity: 0; }\n\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n', '<i class="§fl" id="§fl"></i><div class="§cnt" id="§cnt">2/3</div><div class="§trk"><i id="§bar" style="transform:scaleX(0.3333333333333333)"></i></div><div class="§tg" id="§g0x" style="top:640px">TROP CHÈRE<em id="§s0"></em></div><div class="§tg" id="§g1x" style="top:790px">NE SE VEND PAS<em id="§s1"></em></div><div class="§tg" id="§g2x" style="top:940px">REFUSE DE NÉGOCIER<em id="§s2"></em></div><div id="§cream"><i style="left:-180px;top:-160px;width:620px;height:620px"></i><i style="left:760px;top:1380px;width:520px;height:520px"></i></div><div class="§dk" id="§non" style="top:600px;font-size:340px">NON<span class="§br">.</span></div><i class="§ul" id="§nul" style="left:300px;top:960px;width:480px"></i><div class="§dk" id="§sav" style="top:1030px;font-size:66px">SAVOIR LE DIRE</div>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      bar(2, at("deuxième") - 0.1);\n      punch("cnt", at("deuxième"), 1.35);\n      pre("g0x", { opacity: 0, x: -160, rotation: -3 }); go("g0x", { opacity: 1, x: 0, rotation: 0 }, at("chère") - 0.15, 0.3, "expo.out");\n      tl.fromTo($("s0"), { scaleX: 0 }, { scaleX: 1, duration: 0.22, ease: "power3.out", immediateRender: false }, at("chère") + 0.35);\n      pre("g1x", { opacity: 0, x: -160, rotation: -3 }); go("g1x", { opacity: 1, x: 0, rotation: 0 }, at("modèle") - 0.15, 0.3, "expo.out");\n      tl.fromTo($("s1"), { scaleX: 0 }, { scaleX: 1, duration: 0.22, ease: "power3.out", immediateRender: false }, at("modèle") + 0.35);\n      pre("g2x", { opacity: 0, x: -160, rotation: -3 }); go("g2x", { opacity: 1, x: 0, rotation: 0 }, at("négocier") - 0.15, 0.3, "expo.out");\n      tl.fromTo($("s2"), { scaleX: 0 }, { scaleX: 1, duration: 0.22, ease: "power3.out", immediateRender: false }, at("négocier") + 0.35);\n\n      creamOn(at("non") - 0.12);\n      pre("non", { opacity: 0, scale: 2.4 }); go("non", { opacity: 1, scale: 1 }, at("non") - 0.08, 0.16, "expo.in"); shake("non", at("non") + 0.08);\n      ulIn("nul", at("non") + 0.2);\n      pre("sav", { opacity: 0, y: 24 }); go("sav", { opacity: 1, y: 0 }, at("non") + 0.3, 0.25, "expo.out");\n      hideAt("i1", at("chère") - 0.2);\n')}, {'id': '05-regularite', 'sfx': [('whoosh-short', 'troisième', 1, -0.15, 0.3), ('glitch-2', 'aucune', 1, 0, 0.12), ('sparkle', 'faire', 1, 0, 0.25), ('pop', 'chance', 1, -0.05, 0.3), ('impact-bass-2', 'régularité', 1, -0.05, 0.26)], 'shots': [('calendrier', None, 0)], 'items': [], 'extra': ('\n    #§ground { background: radial-gradient(ellipse 130% 75% at 50% 40%, #3b3229 0%, #221d18 48%, #100e0d 100%) !important; }\n    .§num { position: absolute; left: 0; width: 1080px; text-align: center; font: 220px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n    .§bw { position: absolute; left: 100px; width: 880px; opacity: 0; }\n    .§bh { display: flex; align-items: center; gap: 18px; margin: 0 0 16px 8px; font: 36px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; }\n    .§bh i { display: inline-block; width: 58px; height: 58px; border-radius: 50%; border: 3px solid ⟦TEXT⟧; }\n    .§bh b { font-weight: inherit; padding: 2px 8px; border-radius: 8px; }\n    .§bub { position: relative; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 34px 34px 34px 8px; padding: 30px 38px;\n      font: 56px/1.28 ⟦FU⟧, sans-serif; box-shadow: 0 24px 70px rgba(0,0,0,0.5); overflow: hidden; }\n    .§ch { opacity: 0; }\n    .§hl { border-radius: 8px; padding: 0 4px; }\n    .§sk { position: absolute; left: -20px; right: -20px; top: 50%; height: 12px; margin-top: -6px; background: ⟦LINE⟧;\n      border-radius: 8px; transform-origin: 0 50%; transform: rotate(-3deg) scaleX(0); }\n    .§xt { position: absolute; left: 30px; width: 1020px; text-align: center; font: 92px/1.06 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      opacity: 0; text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§fl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: ⟦TEXT⟧; opacity: 0; pointer-events: none; }\n    .§vu { margin: 14px 12px 0 0; text-align: right; font: 34px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; letter-spacing: 0.04em; }\n    .§bg img, .§vid { filter: saturate(0.9) brightness(0.86) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.6) 0%, rgba(10,10,10,0.22) 28%, rgba(10,10,10,0.18) 55%, rgba(10,10,10,0.5) 74%, rgba(10,10,10,0.82) 100%) !important; }\n    .§ico { position: absolute; left: 470px; width: 140px; height: 140px; overflow: visible; fill: none; stroke-linecap: round;\n      stroke-linejoin: round; stroke-width: 11; opacity: 0; }\n\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n\n    .§cnt { color: #0A0A0A !important; text-shadow: none !important; }\n    .§trk { background: rgba(10,10,10,0.14) !important; }\n    .§wk { position: absolute; top: 1020px; width: 300px; text-align: center; font: 50px/1 ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; }\n    .§wv { position: absolute; top: 470px; width: 300px; text-align: center; font: 150px/1 ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; }\n    .§bar { position: absolute; width: 220px; border-radius: 22px 22px 6px 6px; transform: scaleY(0); transform-origin: 50% 100%; }\n    .§base { position: absolute; left: 110px; top: 1000px; width: 860px; height: 8px; border-radius: 4px; background: #0A0A0A; opacity: 0; }\n', '<div id="§cream"><i style="left:-180px;top:-160px;width:620px;height:620px"></i><i style="left:760px;top:1380px;width:520px;height:520px"></i></div><i class="§fl" id="§fl"></i><div class="§cnt" id="§cnt">3/3</div><div class="§trk"><i id="§bar" style="transform:scaleX(0.6666666666666666)"></i></div><div class="§dk" id="§sv" style="top:470px;font-size:104px">DES SEMAINES<br><span class="§br">SANS VENTE</span></div><i class="§base" id="§base"></i><i class="§bar" id="§b0" style="left:190px;top:960px;height:40px;background:rgba(10,10,10,0.18)"></i><i class="§bar" id="§b1" style="left:670px;top:640px;height:360px;background:#8B7355"></i><div class="§wv" id="§v0" style="left:150px;top:780px">0</div><div class="§wv br" id="§v1" style="left:630px;color:#8B7355">3</div><div class="§wk" id="§k0" style="left:150px">SEMAINE 1</div><div class="§wk" id="§k1" style="left:630px">SEMAINE 2</div><div class="§dk" id="§ch" style="top:470px;font-size:96px">LA CHANCE<i class="§ul" id="§chs" style="left:250px;top:44px;width:580px;background:#0A0A0A"></i></div><div class="§dk" id="§reg" style="top:640px;font-size:132px">LA <span class="§br">RÉGULARITÉ</span></div><i class="§ul" id="§rul" style="left:140px;top:800px;width:800px"></i>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n\n      creamOn(0, 0); bar(3, at("troisième") - 0.1); punch("cnt", at("troisième"), 1.35);\n      pre("sv", { opacity: 0, scale: 1.4 }); go("sv", { opacity: 1, scale: 1 }, at("troisième") + 0.35, 0.2, "expo.out"); hideAt("sv", at("suivante") - 0.2);\n      pre("base", { opacity: 0 }); go("base", { opacity: 1 }, at("semaines") - 0.2, 0.2);\n      pre("k0", { opacity: 0, y: 20 }); go("k0", { opacity: 1, y: 0 }, at("semaines") - 0.1, 0.2);\n      tl.fromTo($("b0"), { scaleY: 0 }, { scaleY: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }, at("aucune"));\n      popIn("v0", at("aucune"), 0.5); shake("v0", at("vente") + 0.05);\n      pre("k1", { opacity: 0, y: 20 }); go("k1", { opacity: 1, y: 0 }, at("suivante") - 0.15, 0.2);\n      tl.fromTo($("b1"), { scaleY: 0 }, { scaleY: 1, duration: 0.45, ease: "back.out(1.6)", immediateRender: false }, at("faire") - 0.05);\n      pre("v1", { opacity: 0, y: 60 }); go("v1", { opacity: 1, y: 0 }, at("faire"), 0.3, "back.out(2)");\n      roll("v1", 0, 3, at("faire"), 0.4, null); flash(at("trois") + 0.05);\n      var out = at("différence") - 0.15;\n      ["base", "b0", "b1", "v0", "v1", "k0", "k1"].forEach(function (id) { tl.fromTo($(id), { opacity: 1 }, { opacity: 0, duration: 0.15, immediateRender: false }, out); });\n      pre("ch", { opacity: 0, scale: 1.3 }); go("ch", { opacity: 1, scale: 1 }, at("chance") - 0.1, 0.2, "expo.out");\n      ulIn("chs", at("chance") + 0.25);\n      pre("reg", { opacity: 0, scale: 2 }); go("reg", { opacity: 1, scale: 1 }, at("régularité") - 0.08, 0.16, "expo.in");\n      shake("reg", at("régularité") + 0.08); flash(at("régularité") + 0.05); ulIn("rul", at("régularité") + 0.25);\n')}, {'id': '06-modele', 'sfx': [('whoosh-cinematic', 'pourtant', 1, -0.2, 0.2), ('click', 'stock', 1, 0.1, 0.4), ('click', 'crédit', 1, 0.1, 0.4), ('click', 'bloqué', 1, 0.1, 0.4), ('impact-bass-1', 'compétences', 1, -0.05, 0.24)], 'shots': [('h-casquette', None, '50% 50%'), ('h-debout', 'modèle', '50% 50%'), ('aerien-rangees', 'stock', 0), ('parking-haut', 'crédit', 0), ('h-cactus', 'bloqué', '50% 50%')], 'items': [('title', 'REPARTIR DE ZÉRO ?', 'zéro', 230, 96, 't'), ('title', 'JE CHOISIRAIS|ENCORE CE MODÈLE', 'choisirais', 230, 92, 't')], 'extra': ('\n    #§ground { background: radial-gradient(ellipse 130% 75% at 50% 40%, #3b3229 0%, #221d18 48%, #100e0d 100%) !important; }\n    .§num { position: absolute; left: 0; width: 1080px; text-align: center; font: 220px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n    .§bw { position: absolute; left: 100px; width: 880px; opacity: 0; }\n    .§bh { display: flex; align-items: center; gap: 18px; margin: 0 0 16px 8px; font: 36px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; }\n    .§bh i { display: inline-block; width: 58px; height: 58px; border-radius: 50%; border: 3px solid ⟦TEXT⟧; }\n    .§bh b { font-weight: inherit; padding: 2px 8px; border-radius: 8px; }\n    .§bub { position: relative; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 34px 34px 34px 8px; padding: 30px 38px;\n      font: 56px/1.28 ⟦FU⟧, sans-serif; box-shadow: 0 24px 70px rgba(0,0,0,0.5); overflow: hidden; }\n    .§ch { opacity: 0; }\n    .§hl { border-radius: 8px; padding: 0 4px; }\n    .§sk { position: absolute; left: -20px; right: -20px; top: 50%; height: 12px; margin-top: -6px; background: ⟦LINE⟧;\n      border-radius: 8px; transform-origin: 0 50%; transform: rotate(-3deg) scaleX(0); }\n    .§xt { position: absolute; left: 30px; width: 1020px; text-align: center; font: 92px/1.06 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      opacity: 0; text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§fl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: ⟦TEXT⟧; opacity: 0; pointer-events: none; }\n    .§vu { margin: 14px 12px 0 0; text-align: right; font: 34px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; letter-spacing: 0.04em; }\n    .§bg img, .§vid { filter: saturate(0.9) brightness(0.86) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.6) 0%, rgba(10,10,10,0.22) 28%, rgba(10,10,10,0.18) 55%, rgba(10,10,10,0.5) 74%, rgba(10,10,10,0.82) 100%) !important; }\n    .§ico { position: absolute; left: 470px; width: 140px; height: 140px; overflow: visible; fill: none; stroke-linecap: round;\n      stroke-linejoin: round; stroke-width: 11; opacity: 0; }\n\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n', '<i class="§fl" id="§fl"></i><div class="§row" id="§r0" style="top:560px"><svg class="§ri" viewBox="0 0 140 140"><path d="M20 46 L70 22 L120 46 V100 L70 124 L20 100 Z M20 46 L70 70 L120 46 M70 70 V124"/></svg><b>PAS DE STOCK</b><div class="§bx"><i id="§f0"></i><svg id="§t0" viewBox="0 0 54 54"><path d="M8 28 L22 42 L46 12"/></svg></div></div><div class="§row" id="§r1" style="top:700px"><svg class="§ri" viewBox="0 0 140 140"><path d="M16 34 H124 V108 H16 Z M16 56 H124 M32 86 H64"/></svg><b>PAS DE CRÉDIT</b><div class="§bx"><i id="§f1"></i><svg id="§t1" viewBox="0 0 54 54"><path d="M8 28 L22 42 L46 12"/></svg></div></div><div class="§row" id="§r2" style="top:840px"><svg class="§ri" viewBox="0 0 140 140"><path d="M40 64 H100 V122 H40 Z M52 64 V44 A18 18 0 0 1 88 44 V64 M70 86 V100"/></svg><b>PAS D\'ARGENT BLOQUÉ</b><div class="§bx"><i id="§f2"></i><svg id="§t2" viewBox="0 0 54 54"><path d="M8 28 L22 42 L46 12"/></svg></div></div><div id="§cream"><i style="left:-180px;top:-160px;width:620px;height:620px"></i><i style="left:760px;top:1380px;width:520px;height:520px"></i></div><div class="§dk" id="§cp" style="top:560px;font-size:120px">COMPÉTENCES</div><div class="§dk" id="§gt" style="top:700px;font-size:150px;color:#8B7355">&gt;</div><div class="§dk" id="§ca" style="top:870px;font-size:110px;color:rgba(10,10,10,0.45)">CAPITAL<i class="§ul" id="§cas" style="left:290px;top:48px;width:500px;background:#0A0A0A"></i></div>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      pre("r0", { opacity: 0, x: 90 }); go("r0", { opacity: 1, x: 0 }, at("stock") - 0.15, 0.26, "expo.out");\n      pre("f0", { opacity: 0 }); go("f0", { opacity: 1 }, at("stock") + 0.1, 0.12);\n      pre("t0", { opacity: 0, scale: 0.4 }); go("t0", { opacity: 1, scale: 1 }, at("stock") + 0.12, 0.22, "back.out(3)");\n      pre("r1", { opacity: 0, x: 90 }); go("r1", { opacity: 1, x: 0 }, at("crédit") - 0.15, 0.26, "expo.out");\n      pre("f1", { opacity: 0 }); go("f1", { opacity: 1 }, at("crédit") + 0.1, 0.12);\n      pre("t1", { opacity: 0, scale: 0.4 }); go("t1", { opacity: 1, scale: 1 }, at("crédit") + 0.12, 0.22, "back.out(3)");\n      pre("r2", { opacity: 0, x: 90 }); go("r2", { opacity: 1, x: 0 }, at("bloqué") - 0.15, 0.26, "expo.out");\n      pre("f2", { opacity: 0 }); go("f2", { opacity: 1 }, at("bloqué") + 0.1, 0.12);\n      pre("t2", { opacity: 0, scale: 0.4 }); go("t2", { opacity: 1, scale: 1 }, at("bloqué") + 0.12, 0.22, "back.out(3)");\n\n      creamOn(at("compétences") - 0.25);\n      pre("cp", { opacity: 0, scale: 1.8 }); go("cp", { opacity: 1, scale: 1 }, at("compétences") - 0.1, 0.16, "expo.in"); shake("cp", at("compétences") + 0.06);\n      popIn("gt", at("pas", 4) - 0.05, 0.3);\n      pre("ca", { opacity: 0, y: 30 }); go("ca", { opacity: 1, y: 0 }, at("capital") - 0.1, 0.22, "expo.out"); ulIn("cas", at("capital") + 0.2);\n      hideAt("i1", at("stock") - 0.2);\n')}, {'id': '07-fin', 'sfx': [('whoosh-short', 'facile', 1, -0.2, 0.25), ('impact-bass-2', 'vrai', 1, -0.05, 0.24), ('whoosh-cinematic', 'toi', 1, -0.3, 0.2), ('pop', 'gagner', 1, 0, 0.3)], 'shots': [('h-reunion', None, '50% 50%'), ('h-shenzhen', 'vrai', '50% 50%'), ('h-ibiza', "s'apprend", '50% 50%')], 'items': [('title', 'UN VRAI|MÉTIER', 'vrai', 230, 120, 't'), ('title', "ET ÇA|S'APPREND", "s'apprend", 230, 120, 't')], 'extra': ('\n    #§ground { background: radial-gradient(ellipse 130% 75% at 50% 40%, #3b3229 0%, #221d18 48%, #100e0d 100%) !important; }\n    .§num { position: absolute; left: 0; width: 1080px; text-align: center; font: 220px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n    .§bw { position: absolute; left: 100px; width: 880px; opacity: 0; }\n    .§bh { display: flex; align-items: center; gap: 18px; margin: 0 0 16px 8px; font: 36px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; }\n    .§bh i { display: inline-block; width: 58px; height: 58px; border-radius: 50%; border: 3px solid ⟦TEXT⟧; }\n    .§bh b { font-weight: inherit; padding: 2px 8px; border-radius: 8px; }\n    .§bub { position: relative; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 34px 34px 34px 8px; padding: 30px 38px;\n      font: 56px/1.28 ⟦FU⟧, sans-serif; box-shadow: 0 24px 70px rgba(0,0,0,0.5); overflow: hidden; }\n    .§ch { opacity: 0; }\n    .§hl { border-radius: 8px; padding: 0 4px; }\n    .§sk { position: absolute; left: -20px; right: -20px; top: 50%; height: 12px; margin-top: -6px; background: ⟦LINE⟧;\n      border-radius: 8px; transform-origin: 0 50%; transform: rotate(-3deg) scaleX(0); }\n    .§xt { position: absolute; left: 30px; width: 1020px; text-align: center; font: 92px/1.06 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      opacity: 0; text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§fl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: ⟦TEXT⟧; opacity: 0; pointer-events: none; }\n    .§vu { margin: 14px 12px 0 0; text-align: right; font: 34px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; letter-spacing: 0.04em; }\n    .§bg img, .§vid { filter: saturate(0.9) brightness(0.86) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.6) 0%, rgba(10,10,10,0.22) 28%, rgba(10,10,10,0.18) 55%, rgba(10,10,10,0.5) 74%, rgba(10,10,10,0.82) 100%) !important; }\n    .§ico { position: absolute; left: 470px; width: 140px; height: 140px; overflow: visible; fill: none; stroke-linecap: round;\n      stroke-linejoin: round; stroke-width: 11; opacity: 0; }\n\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n', '<i class="§fl" id="§fl"></i><div class="§tg" id="§af" style="top:420px;text-align:center;font-size:72px">L\'ARGENT FACILE<em id="§afs"></em></div><div id="§cream"><i style="left:-180px;top:-160px;width:620px;height:620px"></i><i style="left:760px;top:1380px;width:520px;height:520px"></i></div><img id="§logo" src="assets/img/charte-logo-dk.svg" style="position:absolute;left:340px;top:330px;width:400px;opacity:0"><div class="§dk" id="§et" style="top:560px;font-size:180px">ET <span class="§br">TOI</span> ?</div><div class="§dk" id="§q" style="top:780px;font-size:62px;line-height:1.12">UNE SEMAINE ENTIÈRE<br>SANS SAVOIR COMBIEN<br>TU VAS GAGNER ?</div><div class="§dk" id="§com" style="top:1090px;font-size:44px;font-family:⟦FU⟧,sans-serif;letter-spacing:0.06em">DIS-LE EN COMMENTAIRE</div><svg id="§bub2" viewBox="0 0 140 140" style="position:absolute;left:480px;top:1150px;width:120px;height:120px;overflow:visible;fill:none;stroke:#8B7355;stroke-width:10;stroke-linecap:round;stroke-linejoin:round;opacity:0"><path d="M20 28 H120 V96 H62 L36 120 V96 H20 Z M44 54 H96 M44 72 H80"/></svg>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n\n      popIn("af", at("facile") - 0.3, 0.7);\n      tl.fromTo($("afs"), { scaleX: 0 }, { scaleX: 1, duration: 0.25, ease: "power3.out", immediateRender: false }, at("facile") + 0.15);\n      hideAt("af", at("vrai") - 0.12);\n      creamOn(at("toi") - 0.15);\n      pre("logo", { opacity: 0, y: -20 }); go("logo", { opacity: 1, y: 0 }, at("toi") - 0.1, 0.3, "expo.out");\n      pre("et", { opacity: 0, scale: 2 }); go("et", { opacity: 1, scale: 1 }, at("toi") - 0.05, 0.16, "expo.in"); shake("et", at("toi") + 0.1);\n      pre("q", { opacity: 0, y: 30 }); go("q", { opacity: 1, y: 0 }, at("semaine") - 0.1, 0.3, "expo.out");\n      pre("com", { opacity: 0 }); go("com", { opacity: 1 }, at("gagner") - 0.1, 0.3);\n      pre("bub2", { opacity: 0, scale: 0.4 }); go("bub2", { opacity: 1, scale: 1 }, at("gagner"), 0.3, "back.out(2.4)");\n      tl.fromTo($("bub2"), { y: 0 }, { y: -18, duration: 0.3, yoyo: true, repeat: 9, ease: "sine.inOut", immediateRender: false }, at("gagner") + 0.3);\n')}]
BUILDERS = [scene_07 if s.get('kind') == 'sig' else scene_08 if s.get('kind') == 'end' else gen(s) for s in GEN_SPECS]


# ---------------------------------------------------------------------------------------------------------------------

def subs_html(chunks_words, scene_end):
    """chunks_words: list of lists of (token, local start, local end)"""
    out = []
    for ci, ch in enumerate(chunks_words):
        last_end = ch[-1][2]
        if ci + 1 < len(chunks_words):
            nxt = chunks_words[ci + 1][0][1]
            o = nxt - 0.06 if nxt - last_end < 0.9 else last_end + 0.45
        else:
            o = last_end + 0.5 if scene_end - last_end > 0.9 else None
        spans = []
        for tok, s, e in ch:
            key = " sub-key" if "*" in tok else ""
            spans.append(f'<span class="§w sub-w{key}" data-cue="{s:.3f}">{display(tok)}</span>')
        do = f' data-out="{max(o, ch[-1][1] + 0.2):.3f}"' if o is not None else ""
        out.append(f'<div class="§chunk sub-chunk"{do}>' + " ".join(spans) + "</div>")
    return "\n      ".join(out)


def build():
    charte.fonts(HERE)
    d, prov = load_words()
    B, spans = boundaries(d, prov)
    words = d["words"]
    os.makedirs("compositions/frames", exist_ok=True)
    frames, sfx_all = [], []
    for n, (sc, (i, j), mk) in enumerate(zip(SCENES, spans, BUILDERS), 1):
        a, b = B[n - 1], B[n]
        dur = round(b - a, 3)
        P = f"r{n}-"
        toks = scene_tokens(sc)
        W = [[norm(t), round(words[k]["start"] - a, 3), round(words[k]["end"] - a, 3)] for t, k in zip(toks, range(i, j))]
        # chunks with local timings
        cw, k = [], 0
        for ch in sc["chunks"]:
            tt = [t for t in ch.split(" ") if t]
            cw.append([(t, W[k + m][1], W[k + m][2]) for m, t in enumerate(tt)]); k += len(tt)
        globals().update(CUR_W=W, CUR_DUR=dur)
        css, st, hud, js, halo, sfx = mk()
        # every cue used in the js must exist in this scene's words
        names = [w[0] for w in W]
        for m in re.finditer(r'at(?:End)?\("([^"]+)"(?:,\s*(\d+))?\)', js):
            if names.count(m.group(1)) < int(m.group(2) or 1):
                raise SystemExit(f"build: scene {sc['id']}: cue {m.group(1)} #{m.group(2) or 1} not in the voice")
        for name, w, occ, off, vol in sfx:
            t = off if w is None else [x[1] for x in W if x[0] == w][occ - 1] + off
            sfx_all.append([name, round(a + max(0, t), 3), vol])
        html = f"""<template>
  <style>{SHARED_CSS}{css}  </style>

  <div id="root" data-composition-id="{sc['id']}" data-width="1080" data-height="1920" data-duration="{dur}">
    <div id="§ground" class="clip §ground" data-start="0" data-duration="{dur}" data-track-index="0">
      <div id="§halo" class="§halo" style="left:{halo[0]}px;top:{halo[1]}px"></div>
      <div class="§grain"></div>
    </div>
    <div id="§push" class="§cam"><div id="§shk" class="§cam"><div id="§cran" class="§cam">
      {st}
    </div></div></div>
    <div id="§hud" class="§cam §hudcam">
      {hud}
    </div>
    <div id="§sub" class="§sub">
      {subs_html(cw, dur)}
    </div>
  </div>

  <script src="assets/vendor/gsap.min.js"></script>
  <script>
    (function () {{
      var FID = "{sc['id']}", P = "§", DUR = {dur};
      // word cues of this scene (local seconds), written by build.py from the voice timings
      var W = {json.dumps(W, ensure_ascii=False)};
{SHARED_JS}
      tl.fromTo($("push"), {{ scale: 1 }}, {{ scale: 1 + Math.min(0.012 * DUR, 0.05), duration: DUR, ease: "none" }}, 0);
      tl.fromTo($("hud"), {{ scale: 1 }}, {{ scale: 1 + 0.005 * DUR, duration: DUR, ease: "none" }}, 0);
{js}
      subs();
      tl.set({{}}, {{}}, DUR);
      window.__timelines = window.__timelines || {{}};
      window.__timelines[FID] = tl;
    }})();
  </script>
</template>
"""
        html = charte.apply(html.replace("§", P).replace("⟦FONT_FACES⟧", charte.font_face_css()))
        src = f"compositions/frames/{sc['id']}.html"
        open(src, "w", encoding="utf-8").write(html)
        frames.append(dict(n=n, id=sc["id"], name=sc["name"], start=a, end=b, dur=dur, src=src,
                           vo=" ".join(display(t) for t in toks)))
    total = round(B[-1], 3)
    json.dump({"provisional": prov, "total": total, "frames": frames}, open("timings.json", "w"), ensure_ascii=False, indent=1)
    sfx_all.sort(key=lambda x: x[1])
    open("assets/audio/sfx-events.json", "w").write("[" + ",\n ".join(json.dumps(e) for e in sfx_all) + "]\n")
    write_storyboard(frames, total)
    print(("PROVISIONAL timing (brief windows)" if prov else "timing from " + REAL) + f": {len(frames)} frames, {total:.2f} s")
    for f in frames:
        print(f"  {f['n']} {f['id']:<15} {f['start']:6.2f} -> {f['end']:6.2f}  ({f['dur']:.2f} s)")


def write_storyboard(frames, total):
    s = f"""---
format: 1080x1920
duration: "{total}s"
message: "Ma pire marge en 16 ans : une Ferrari 360 achetée sur photos sans contrôle, moteur déposé, plus d'un an immobilisée, revendue avec 16 800 € de perte ; trois erreurs à ne pas refaire."
arc: Hook → Setup → Turn → Diagnosis → Struggle → Payoff → Lessons → CTA
audience: "Marchands et passionnés automobiles"
mode: autonomous
captions: disabled
music: "pre-mixed with voice and SFX in assets/audio/mix.wav (mounted at root by the orchestrator)"
direction: "découpage écrit par Guillaume (SCRIPT.md), reel 9:16"
styleframes: "aucune"
patterns: ../patterns/STORYBOARD-CRAFT.md, ../patterns/PATTERNS.md
---

<!-- generated by build.py: edit build.py, not this file -->

## Video direction

- **One world** : fond #0A0A0A, accent unique #FB8000, texte blanc ; titres Anton en capitales avec le trait orange tracé dessous ; sous-titres de la voix mot par mot, mot-clé en orange.
- **Seams** : coupes franches sur la voix à chaque scène (whoosh court).
- **Timing** : chaque animation est posée sur un mot de la voix (build.py), les durées des scènes suivent la piste voix.
- **Negative list** : aucun billet ni espèce ; jamais plus de 6 mots par bloc de texte ; rouge sombre réservé à la jauge de température et aux culasses ; photos réelles désaturées, cadre orange, plaques floutées.

"""
    for f in frames:
        s += f"""## Frame {f['n']}: {f['name']} · {f['start']:.2f} → {f['end']:.2f}

- scene: {f['name']}
- duration: {f['dur']:.2f}s
- transition_in: cut
- status: animated
- src: {f['src']}
- voiceover: "{f['vo']}"
- type: {"hook" if f['n'] == 1 else "cta" if f['n'] == len(frames) else "demo"}
- blueprint: none
- focal: {f['name']}
- rules: kinetic-beat-slam, svg-path-draw, counting-dynamic-scale
- world: dark
- handoff_in: aucun raccord de caméra (coupe franche voulue, changement de scène sur la voix)
- handoff_out: aucun raccord de caméra (coupe franche voulue, changement de scène sur la voix)

"""
    open("STORYBOARD.md", "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    build()
