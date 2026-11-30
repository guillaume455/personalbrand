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
 dict(id="01-hook", name="Hook", window=(0, 3), chunks=[
   "Un morceau de scotch.", "C'est tout ce qu'il a fallu", "pour vendre cette voiture."]),
 dict(id="02-promesse", name="Promesse", window=(3, 6), chunks=[
   "Reste jusqu'au bout,", "je te donne", "les quatre *vérifications*", "qui t'évitent ça."]),
 dict(id="03-histoire", name="L'histoire", window=(6, 12), chunks=[
   "Un acheteur *français*.", "Une vente aux *enchères*,", "en Italie.", "Un prix très *intéressant*.", "Il achète sur *photos*."]),
 dict(id="04-revelation", name="La révélation", window=(12, 19), chunks=[
   "Le jour où il récupère", "la voiture~:", "voyant moteur *allumé*.", "Sur les photos,", "le vendeur l'avait *caché*",
   "avec de l'*adhésif*."]),
 dict(id="05-pivot", name="Le pivot", window=(19, 24), chunks=[
   "Mais le vrai *problème*,", "ce n'est pas le scotch.", "C'est qu'il ne savait pas", "d'où *sortait*", "cette voiture."]),
 dict(id="06-bascule", name="La bascule", window=(24, 31), chunks=[
   "Que tu achètes une voiture", "ou que tu la vendes", "pour quelqu'un,", "c'est ton *nom*", "qui est dessus.", "Alors voilà",
   "ce que je *vérifie*", "à chaque fois."]),
 dict(id="07-verif1", name="Vérification 1", window=(31, 34), chunks=[
   "Un~:", "d'où elle *vient*,", "et par combien de *mains*", "elle est passée."]),
 dict(id="08-verif2", name="Vérification 2", window=(34, 38), chunks=[
   "Deux~:", "l'*historique*.", "Factures, entretiens,", "kilométrage *cohérent*."]),
 dict(id="09-verif3", name="Vérification 3", window=(38, 42), chunks=[
   "Trois~:", "le tableau de bord", "au *démarrage*.", "Les voyants s'allument,", "puis s'*éteignent*."]),
 dict(id="10-verif4", name="Vérification 4", window=(42, 46), chunks=[
   "Quatre~:", "une visio en *direct*.", "Et c'est *moi* qui décide", "ce que je veux voir."]),
 dict(id="11-regle", name="La règle", window=(46, 49), chunks=[
   "Une bonne affaire,", "ça se *vérifie*.", "Ça ne se *devine* pas."]),
 dict(id="12-signature", name="Signature", window=(49, 52), chunks=[
   "Moi, c'est", "*Guillaume~Herbin*,", "fondateur", "du programme *FORGE*."]),
 dict(id="13-fin", name="Carton de fin", window=(52, 55), chunks=[
   "Si tu veux", "apprendre ce *métier*,", "*abonne-toi*."]),
]
SPOKEN_SYL = {"2010": 4, "3000": 3, "13000": 3, "guillaumeherbin": 4}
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


# ---- drawn elements: dashboard, engine light, tape, cards, boxes
ENGINE_ICON = ('<path d="M14 30 h8 v-8 h10 v-6 h22 v6 h8 l8 8 h6 v-6 h6 v28 h-6 v-6 h-6 l-8 10 h-30 l-8 -8 h-10 v8 h-6 z" '
               'stroke-width="4" stroke-linejoin="round"/>')


def dash(did, x, y, w, extra_icons=False):
    """a drawn dashboard: two gauges and a row of warning lights, the engine light (id <did>-eng) in the middle"""
    icons = ""
    if extra_icons:
        for k, cx in enumerate([150, 250, 470, 570]):
            icons += (f'<g id="§{did}-i{k}" class="§ico" transform="translate({cx - 30},300)">'
                      f'<circle cx="30" cy="30" r="22" stroke-width="4"/><path d="M30 18 v14 M30 38 v4" stroke-width="5" stroke-linecap="round"/></g>')
    return (f'<svg id="§{did}" viewBox="0 0 720 400" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{w * 400 / 720:.0f}px;overflow:visible">'
            '<rect x="10" y="10" width="700" height="380" rx="60" fill="#121212" stroke="#2e2e2e" stroke-width="4"/>'
            '<g fill="none" stroke="⟦TEXT⟧" stroke-width="6" stroke-linecap="round">'
            '<path d="M70 250 A120 120 0 1 1 290 250"/><path d="M430 250 A120 120 0 1 1 650 250"/>'
            '<path d="M180 250 L120 160" stroke="⟦LINE⟧" stroke-width="8"/><path d="M540 250 L600 175" stroke="⟦LINE⟧" stroke-width="8"/></g>'
            + icons +
            f'<g id="§{did}-eng" transform="translate(261,228) scale(1.8)"><g class="§engl" fill="none">{ENGINE_ICON}</g></g>'
            '</svg>')


def tape(tid, x, y, w=220, rot=-12):
    return (f'<svg id="§{tid}" viewBox="0 0 220 90" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{w * 90 / 220:.0f}px;overflow:visible;'
            f'transform:rotate({rot}deg);opacity:0">'
            '<path d="M6 8 L14 2 L20 10 L28 3 L34 9 L190 4 L196 11 L204 4 L212 12 L216 6 L214 84 L206 88 L200 80 L192 87 L186 81 L30 86 L24 79 L16 88 L10 80 L4 86 Z" '
            'fill="#F8F6F3" fill-opacity="0.92" stroke="⟦LINE⟧" stroke-width="3"/>'
            '<path d="M40 30 L180 26 M40 58 L180 54" stroke="#8B7355" stroke-opacity="0.35" stroke-width="3"/></svg>')


DRAW_CSS = """
    .§engl path { stroke: #3a3a3a; stroke-width: 4; }
    .§lit .§engl path { stroke: ⟦TEXT⟧; fill: rgba(248,246,243,0.35); stroke-width: 5; }
    .§ico { fill: none; stroke: #3a3a3a; }
    .§glowe { position: absolute; width: 260px; height: 260px; border-radius: 50%; opacity: 0;
      background: radial-gradient(closest-side, rgba(248,246,243,0.45), rgba(139,115,85,0.25) 55%, rgba(139,115,85,0)); }
    .§card { position: absolute; left: 110px; width: 860px; height: 170px; border-radius: 22px; background: #121212; border: 3px solid ⟦LINE⟧; opacity: 0; }
    .§card svg { position: absolute; left: 30px; top: 30px; width: 110px; height: 110px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 7;
      stroke-linecap: round; stroke-linejoin: round; }
    .§ct { position: absolute; left: 170px; top: 0; height: 170px; display: flex; align-items: center; font: 66px/1.05 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; }
    .§boxes { position: absolute; left: 240px; top: 1130px; width: 600px; height: 110px; }
    .§bx { position: absolute; top: 0; width: 110px; height: 110px; border-radius: 16px; border: 4px solid ⟦LINE⟧; background: rgba(10,10,10,0.7); }
    .§bx svg { position: absolute; left: 12px; top: 12px; width: 78px; height: 78px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 12;
      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }
    .§num { position: absolute; left: 70px; top: 270px; font: 300px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; }
    .§vt { position: absolute; left: 330px; top: 330px; width: 700px; font: 96px/1.02 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; }
    .§vs { position: absolute; left: 330px; top: 540px; width: 700px; font: 40px/1.2 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; letter-spacing: 0.04em; opacity: 0.85; }
"""
CHECK = '<path d="M8 42 L30 64 L70 16"/>'


def boxes(n_checked_before=0):
    out = '<div class="§boxes" id="§bxs">'
    for k in range(4):
        out += f'<div class="§bx" id="§bx{k}" style="left:{k * 160}px"><svg viewBox="0 0 78 78" id="§ck{k}">{CHECK}</svg></div>'
    return out + "</div>"


BOX_JS = """
      function checked(n) { for (var k = 0; k < n; k++) tl.set($("ck" + k), { opacity: 1 }, 0); }
      function check(k, t) {
        tl.fromTo($("ck" + k), { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: 0.18, ease: "expo.in", immediateRender: false }, t);
        tl.fromTo($("bx" + k), { scale: 1 }, { scale: 1.15, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false }, t + 0.15);
      }
      function light(id, t) { tl.set($(id), { className: $(id).getAttribute("class") + " " + P + "lit" }, t); }
"""
LIT_JS = """
      function setlit(id, on, t) { tl.call(function () { $(id).classList.toggle(P + "lit", on); }, null, t); tl.set($(id), { attr: { "data-l": on ? 1 : 0 } }, t); }
"""


def scene_01():
    css = BIG_CSS + DRAW_CSS + """
    #§pv { position: absolute; left: 0; top: 1120px; width: 1080px; text-align: center; font: 52px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }
    #§sold { position: absolute; left: 640px; top: 640px; padding: 12px 26px; border: 5px solid ⟦LINE⟧; border-radius: 10px; background: rgba(10,10,10,0.88);
      font: 66px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; transform: rotate(8deg); opacity: 0; }
    """
    st = ('<div class="§glowe" id="§gl" style="left:410px;top:810px"></div>' + dash("d", 180, 640, 720)
          + tape("tp", 440, 899, 200, -10))
    hud = ('<div id="§h1" class="§big" style="top:300px">UN MORCEAU<br>DE SCOTCH</div>'
           '<div id="§sold">VENDUE</div><div id="§pv">4 VÉRIFICATIONS À LA FIN</div>')
    js = """
      // frame 0: the text is there and moving, the engine light is on and pulsing
      $("d-eng").classList.add(P + "lit");
      tl.fromTo($("h1"), { scale: 1.12 }, { scale: 1, duration: 0.5, ease: "expo.out", immediateRender: true }, 0);
      tl.fromTo($("d"), { y: 60 }, { y: 0, duration: 0.6, ease: "expo.out", immediateRender: true }, 0);
      tl.fromTo($("gl"), { opacity: 0.9 }, { opacity: 0.35, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: true }, 0);
      // the tape flies in and sticks on the light
      var s = at("scotch") - 0.1;
      tl.fromTo($("tp"), { opacity: 1, x: 520, y: -260, rotation: 30 }, { x: 0, y: 0, rotation: -10, duration: 0.3, ease: "power3.in", immediateRender: false }, s - 0.3);
      tl.set($("tp"), { opacity: 0 }, 0); tl.set($("tp"), { opacity: 1 }, s - 0.3);
      tl.set($("gl"), { opacity: 0 }, s);
      shake("shk", s + 0.02, 12);
      // hard cut: closer
      tl.set($("cran"), { scale: 1.22, y: -60 }, at("c'est") - 0.05);
      pre("sold", { opacity: 0, scale: 1.8 }); go("sold", { opacity: 1, scale: 1 }, at("vendre") - 0.1, 0.16, "expo.in");
      pre("pv", { opacity: 0, y: 20 }); go("pv", { opacity: 1, y: 0 }, at("voiture") + 0.1, 0.2);
    """
    sfx = [("pop", "scotch", 1, -.1, .26)]
    return css, st, hud, js, (540, 900), sfx


def scene_02():
    css = DRAW_CSS + """
    #§bxs { top: 760px; }
    #§fin { position: absolute; left: 0; top: 500px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }
    """
    hud = title("t2", ["4 VÉRIFICATIONS"], 330, 120) + '<div id="§fin">À LA FIN</div>' + boxes()
    js = """
      slam("t2-0", 0.02, { s: 1.3 }); stroke("t2", 0.3);
      pre("fin", { opacity: 0, y: 20 }); go("fin", { opacity: 1, y: 0 }, at("bout") - 0.1, 0.2);
      [0, 1, 2, 3].forEach(function (k) { pre("bx" + k, { opacity: 0, y: 60 }); go("bx" + k, { opacity: 1, y: 0 }, at("quatre") - 0.1 + k * 0.18, 0.25, "back.out(2)"); });
      cam(0, -20, 1.08, at("vérifications"), 0.6);
    """
    return css, "", hud, js, (540, 900), []


def scene_03():
    css = DRAW_CSS + """
    #§tag { position: absolute; left: 520px; top: 1060px; opacity: 0; }
    """
    icons = ['<svg viewBox="0 0 110 110"><circle cx="55" cy="34" r="20"/><path d="M18 100 Q22 62 55 62 Q88 62 92 100"/></svg>',
             '<svg viewBox="0 0 110 110"><path d="M28 50 L62 16 L84 38 L50 72 Z"/><path d="M58 60 L96 98"/><path d="M14 102 L58 102"/></svg>',
             '<svg viewBox="0 0 110 110"><rect x="28" y="8" width="54" height="94" rx="10"/><rect x="36" y="24" width="38" height="50"/><path d="M48 90 L62 90"/></svg>']
    labels = ["ACHETEUR FRANÇAIS", "ENCHÈRES EN ITALIE", "ACHETÉ SUR PHOTOS"]
    hud = "".join(f'<div id="§c{k}" class="§card" style="top:{330 + k * 220}px">{icons[k]}<div class="§ct">{labels[k]}</div></div>' for k in range(3))
    hud += ('<svg id="§tag" viewBox="0 0 480 130" style="width:480px;height:130px;overflow:visible">'
            '<path d="M10 65 L60 10 L470 10 L470 120 L60 120 Z" fill="#0A0A0A" stroke="⟦LINE⟧" stroke-width="6" stroke-linejoin="round"/>'
            '<circle cx="58" cy="65" r="11" fill="none" stroke="⟦LINE⟧" stroke-width="5"/>'
            '<text x="270" y="78" text-anchor="middle" font-family="Fujecka Titre" font-size="40" fill="⟦TEXT⟧">PRIX TRÈS INTÉRESSANT</text></svg>')
    js = """
      var cues = [at("acheteur"), at("vente"), at("photos")];
      [0, 1, 2].forEach(function (k) {
        pre("c" + k, { opacity: 0, x: 140 }); go("c" + k, { opacity: 1, x: 0 }, cues[k] - 0.15, 0.25, "expo.out");
        if (k > 0) go("c" + (k - 1), { opacity: 0.5 }, cues[k] - 0.15, 0.2);
      });
      pre("tag", { opacity: 0, rotation: -25, scale: 0.6 }); go("tag", { opacity: 1, rotation: -4, scale: 1 }, at("prix") - 0.1, 0.3, "back.out(2)");
      cam(0, -15, 1.05, at("italie"), 0.6);
    """
    return css, "", hud, js, (540, 800), []


def scene_04():
    css = DRAW_CSS + """
    #§pol { position: absolute; left: 640px; top: 360px; width: 330px; height: 300px; background: ⟦TEXT⟧; padding: 16px 16px 60px; transform: rotate(6deg); opacity: 0; }
    #§pol .§in { position: relative; width: 100%; height: 100%; background: #0A0A0A; overflow: hidden; }
    #§poll { position: absolute; left: 0; bottom: 14px; width: 100%; text-align: center; font: 32px/1 ⟦FT⟧, sans-serif; color: #0A0A0A; }
    #§hid { position: absolute; left: 0; top: 330px; width: 1080px; text-align: center; font: 96px/1.05 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }
    """
    st = ('<div class="§glowe" id="§gl" style="left:410px;top:810px"></div>' + dash("d", 180, 640, 720) + tape("tp", 440, 899, 200, -10))
    hud = (title("t4", ["VOYANT MOTEUR", "ALLUMÉ"], 300, 110)
           + '<div id="§pol"><div class="§in">' + dash("dm", 0, 70, 298) + tape("tpm", 130, 152, 84, -10).replace("opacity:0", "opacity:1")
           + '</div><div id="§poll">SUR LES PHOTOS</div></div>'
           + '<div id="§hid">CACHÉ AVEC<br>DE L’ADHÉSIF</div>')
    js = """
      $("d-eng").classList.add(P + "lit"); $("dm-eng").classList.add(P + "lit");
      tl.set($("tp"), { opacity: 1 }, 0); tl.set($("gl"), { opacity: 0 }, 0);
      tl.fromTo($("d"), { scale: 0.92 }, { scale: 1, duration: 0.6, ease: "expo.out", immediateRender: true }, 0);
      cam(0, -30, 1.12, at("voiture") - 0.1, 0.5);
      // the tape peels off: the light is on
      var p = at("voyant") - 0.15;
      tl.fromTo($("tp"), { x: 0, y: 0, rotation: -10 }, { x: 420, y: -380, rotation: 50, duration: 0.35, ease: "power3.in", immediateRender: false }, p);
      tl.set($("tp"), { opacity: 0 }, p + 0.36);
      tl.fromTo($("gl"), { opacity: 0 }, { opacity: 0.9, duration: 0.2, immediateRender: false }, p + 0.2);
      tl.fromTo($("gl"), { opacity: 0.9 }, { opacity: 0.35, duration: 0.3, yoyo: true, repeat: 5, ease: "sine.inOut", immediateRender: false }, p + 0.45);
      slam("t4-0", p + 0.25); slam("t4-1", at("allumé") - 0.05); stroke("t4", at("allumé") + 0.15);
      // on the photos: hidden
      go("t4", { opacity: 0, y: -30 }, at("photos") - 0.2, 0.15, "power2.in");
      pre("pol", { opacity: 0, scale: 1.4, rotation: 20 }); go("pol", { opacity: 1, scale: 1, rotation: 6 }, at("photos") - 0.15, 0.3, "expo.out");
      cam(0, 0, 1.0, at("photos") - 0.15, 0.4);
      pre("hid", { opacity: 0, y: 30 }); go("hid", { opacity: 1, y: 0 }, at("caché") - 0.1, 0.2);
      go("pol", { x: 0, y: 330 }, at("caché") - 0.15, 0.3, "power2.inOut");
      shake("shk", at("l'adhésif") + 0.1, 8);
    """
    sfx = [("whoosh-short", "voyant", 1, -.15, .26)]
    return css, st, hud, js, (540, 900), sfx


def scene_05():
    css = DRAW_CSS + """
    #§car5 { opacity: 0; }
    #§q { position: absolute; left: 0; top: 620px; width: 1080px; text-align: center; font: 300px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0; }
    #§where { position: absolute; left: 0; top: 1080px; width: 1080px; text-align: center; font: 90px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }
    """
    st = tape("tp5", 380, 700, 320, -6) + car("car5", 260, 820, 560)
    hud = title("t5", ["LE VRAI PROBLÈME"], 330, 116) + '<div id="§q">?</div><div id="§where">D’OÙ SORT-ELLE ?</div>'
    hud += '<i id="§x5" style="position:absolute;left:350px;top:760px;width:380px;height:12px;background:#8B7355;border-radius:99px;transform:rotate(-8deg) scaleX(0);transform-origin:0 50%"></i>'
    js = """
      slam("t5-0", at("problème") - 0.1); stroke("t5", at("problème") + 0.2);
      tl.set($("tp5"), { opacity: 1 }, 0);
      tl.fromTo($("tp5"), { scale: 1.2 }, { scale: 1, duration: 0.5, ease: "expo.out", immediateRender: true }, 0);
      tl.fromTo($("x5"), { scaleX: 0 }, { scaleX: 1, duration: 0.2, ease: "power3.out", immediateRender: false }, at("scotch") - 0.05);
      // the real question: where does this car come from?
      go("tp5", { opacity: 0, scale: 0.8 }, at("c'est") - 0.1, 0.15); tl.set($("x5"), { opacity: 0 }, at("c'est") - 0.1);
      pre("car5", { opacity: 0, x: 200 }); go("car5", { opacity: 1, x: 0 }, at("c'est") - 0.1, 0.35, "expo.out");
      pre("q", { opacity: 0, scale: 1.6 }); go("q", { opacity: 1, scale: 1 }, at("savait") - 0.1, 0.2, "expo.in");
      go("car5", { opacity: 0.35 }, at("savait"), 0.3);
      pre("where", { opacity: 0, y: 30 }); go("where", { opacity: 1, y: 0 }, at("sortait") - 0.15, 0.2);
    """
    return css, st, hud, js, (540, 900), []


def scene_06():
    css = DRAW_CSS + """
    #§ad { position: absolute; left: 150px; top: 560px; width: 780px; height: 560px; border-radius: 22px; background: #121212; border: 3px solid #2e2e2e; opacity: 0; }
    #§adph { position: absolute; left: 30px; top: 30px; width: 720px; height: 250px; border-radius: 12px; background: #1a1a1a; overflow: hidden; }
    .§ln { position: absolute; left: 30px; height: 22px; border-radius: 11px; background: #2e2e2e; }
    #§nm { position: absolute; left: 30px; top: 420px; width: 720px; height: 100px; border-radius: 14px; border: 3px solid #2e2e2e; }
    #§nml { position: absolute; left: 24px; top: 0; height: 100px; line-height: 100px; font: 30px/100px ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; letter-spacing: 0.1em; opacity: 0.7; }
    #§nmv { position: absolute; left: 230px; top: 0; height: 100px; line-height: 100px; font: 64px/100px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }
    #§bxs { top: 1140px; transform: scale(0.8); transform-origin: 50% 0; }
    """
    hud = (title("t6", ["C’EST TON NOM", "QUI EST DESSUS"], 300, 104)
           + '<div id="§ad"><div id="§adph">' + car("car6", 190, 40, 340) + '</div>'
           '<i class="§ln" style="top:310px;width:520px"></i><i class="§ln" style="top:360px;width:380px"></i>'
           '<div id="§nm"><div id="§nml">VENDEUR</div><div id="§nmv">TON NOM</div></div></div>' + boxes())
    js = """
      pre("ad", { opacity: 0, y: 80 }); go("ad", { opacity: 1, y: 0 }, 0.02, 0.35, "expo.out");
      tl.fromTo($("car6"), { x: -160 }, { x: 0, duration: 0.6, ease: "expo.out", immediateRender: true }, 0);
      cam(0, -10, 1.06, at("vendes") - 0.1, 0.5);
      // your name is on it
      tl.fromTo($("nm"), { borderColor: "#2e2e2e" }, { borderColor: "#8B7355", duration: 0.15, immediateRender: false }, at("nom") - 0.1);
      pre("nmv", { opacity: 0, scale: 1.5 }); go("nmv", { opacity: 1, scale: 1 }, at("nom") - 0.1, 0.2, "expo.in");
      slam("t6-0", at("nom") - 0.15); slam("t6-1", at("dessus") - 0.1); stroke("t6", at("dessus") + 0.1);
      cam(0, -40, 1.12, at("nom") - 0.1, 0.4);
      // what I check every time: the four boxes come back
      go("ad", { opacity: 0, y: -60 }, at("alors") - 0.15, 0.2, "power2.in"); cam(0, 0, 1.0, at("alors") - 0.15, 0.3);
      go("t6", { opacity: 0 }, at("alors") - 0.15, 0.15);
      [0, 1, 2, 3].forEach(function (k) { pre("bx" + k, { opacity: 0, y: 60 }); go("bx" + k, { opacity: 1, y: 0 }, at("alors") - 0.05 + k * 0.15, 0.25, "back.out(2)"); });
      tl.set($("bxs"), { y: -420, scale: 1.4 }, at("alors") - 0.15);
      go("bxs", { scale: 1.2 }, at("vérifie"), 0.6);
    """
    return css, "", hud, js, (540, 900), []


def verif(k, title_html, sub, illus_html, illus_js, cue_check, sfx_extra=None):
    css = DRAW_CSS
    hud = (f'<div class="§num" id="§n">{k + 1}</div><div class="§vt" id="§vt">{title_html}</div><div class="§vs" id="§vs">{sub}</div>'
           + illus_html + boxes())
    js = BOX_JS + f"""
      checked({k});
      pre("n", {{ opacity: 0, scale: 1.6 }}); go("n", {{ opacity: 1, scale: 1 }}, 0.0, 0.18, "expo.in");
      pre("vt", {{ opacity: 0, x: 80 }}); go("vt", {{ opacity: 1, x: 0 }}, 0.12, 0.25, "expo.out");
      pre("vs", {{ opacity: 0 }}); go("vs", {{ opacity: 0.85 }}, 0.4, 0.3);
      {illus_js}
      check({k}, {cue_check});
    """
    sfx = [("impact-bass-1", None, 0, 0.0, .22)] + (sfx_extra or [])
    return css, "", hud, js, (540, 800), sfx


def person_icon(x, y, pid):
    return (f'<svg id="§{pid}" viewBox="0 0 110 140" style="position:absolute;left:{x}px;top:{y}px;width:150px;height:190px;fill:none;stroke:#F8F6F3;'
            'stroke-width:8;stroke-linecap:round;opacity:0"><circle cx="55" cy="38" r="26"/><path d="M10 132 Q14 78 55 78 Q96 78 100 132"/></svg>')


def scene_07():
    illus = "".join(person_icon(90 + i * 240, 760, f"p{i}") for i in range(4))
    illus += "".join(f'<i id="§l{i}" style="position:absolute;left:{230 + i * 240}px;top:850px;width:110px;height:6px;background:#8B7355;transform-origin:0 50%;transform:scaleX(0)"></i>' for i in range(3))
    js = """
      var t0 = at("vient") - 0.2, t1 = at("passée") - 0.1, st = (t1 - t0) / 4;
      [0, 1, 2, 3].forEach(function (i) {
        pre("p" + i, { opacity: 0, y: 30 }); go("p" + i, { opacity: 1, y: 0 }, t0 + i * st, 0.2, "back.out(2)");
        if (i > 0) tl.fromTo($("l" + (i - 1)), { scaleX: 0 }, { scaleX: 1, duration: 0.2, immediateRender: false }, t0 + i * st - 0.15);
      });
    """
    return verif(0, "PROVENANCE", "D’OÙ ELLE VIENT. PAR COMBIEN DE MAINS.", illus, js, 'at("passée") - 0.35')


def scene_08():
    docs = ["FACTURES", "ENTRETIENS", "KILOMÉTRAGE"]
    illus = "".join(f'<div id="§dc{i}" style="position:absolute;left:{90 + i * 310}px;top:720px;width:280px;height:340px;border-radius:14px;background:#121212;'
                    f'border:3px solid #8B7355;opacity:0"><i style="position:absolute;left:30px;top:40px;width:180px;height:16px;border-radius:8px;background:#3a3a3a"></i>'
                    f'<i style="position:absolute;left:30px;top:80px;width:220px;height:16px;border-radius:8px;background:#3a3a3a"></i>'
                    f'<i style="position:absolute;left:30px;top:120px;width:150px;height:16px;border-radius:8px;background:#3a3a3a"></i>'
                    f'<div style="position:absolute;left:0;bottom:36px;width:100%;text-align:center;font:36px/1 \'Fujecka Titre\';color:#F8F6F3">{d}</div></div>'
                    for i, d in enumerate(docs))
    js = """
      var cues = [at("factures"), at("entretiens"), at("kilométrage")];
      [0, 1, 2].forEach(function (i) { pre("dc" + i, { opacity: 0, y: 60, rotation: -6 }); go("dc" + i, { opacity: 1, y: 0, rotation: 0 }, cues[i] - 0.15, 0.25, "back.out(1.8)"); });
    """
    return verif(1, "HISTORIQUE", "FACTURES, ENTRETIENS, KILOMÉTRAGE COHÉRENT.", illus, js, 'at("cohérent") + 0.2')


def scene_09():
    illus = dash("d9", 180, 680, 720, extra_icons=True)
    js = """
      cam(0, -20, 1.06, at("tableau"), 0.6);
      var on = at("s'allument") - 0.1, off = at("s'éteignent") - 0.05;
      tl.call(function () {}, null, 0);
      ["d9-eng", "d9-i0", "d9-i1", "d9-i2", "d9-i3"].forEach(function (id, i) {
        tl.fromTo($(id), { opacity: 0.35 }, { opacity: 1, duration: 0.05, immediateRender: true }, on + i * 0.05);
        tl.fromTo($(id), { opacity: 1 }, { opacity: 0.35, duration: 0.05, immediateRender: false }, off + i * 0.06);
      });
      tl.set($("d9"), { "--x": 0 }, 0);
    """
    css_add = ""
    r = verif(2, "VOYANTS AU<br>DÉMARRAGE", "ILS S’ALLUMENT, PUIS S’ÉTEIGNENT.", illus, js, 'off + 0.3')
    css = r[0] + """
    #§d9 .§engl path, #§d9 .§ico { stroke: ⟦TEXT⟧; }
    """
    return (css,) + r[1:]


def scene_10():
    illus = ('<div id="§ph" style="position:absolute;left:330px;top:640px;width:400px;height:470px;border-radius:50px;background:#050505;border:6px solid #3a3a3a;opacity:0">'
             '<div style="position:absolute;left:18px;top:50px;width:352px;height:350px;border-radius:12px;background:#151515;overflow:hidden">'
             + car("car10", 20, 120, 310) +
             '<div id="§live" style="position:absolute;left:16px;top:16px;padding:6px 14px;border-radius:8px;border:2px solid #8B7355;font:26px/1 \'Fujecka Titre\';color:#F8F6F3">● EN DIRECT</div>'
             '<div id="§me10" style="position:absolute;right:14px;bottom:14px;width:110px;height:140px;border-radius:10px;background:#0A0A0A;border:2px solid #8B7355;overflow:hidden">'
             '<img src="assets/img/guillaume-forge.png" style="width:100%;height:100%;object-fit:cover;object-position:50% 15%"></div></div></div>'
             '<div id="§dec" style="position:absolute;left:0;top:1220px;width:1080px;text-align:center;font:52px/1 \'Fujecka Titre\';color:#F8F6F3;opacity:0"></div>')
    js = """
      pre("ph", { opacity: 0, y: 80, rotation: -4 }); go("ph", { opacity: 1, y: 0, rotation: -2 }, at("visio") - 0.2, 0.35, "expo.out");
      tl.fromTo($("live"), { opacity: 1 }, { opacity: 0.4, duration: 0.4, yoyo: true, repeat: 7, ease: "sine.inOut", immediateRender: false }, at("visio"));
      // I decide what I want to see: the camera moves to the dashboard
      tl.fromTo($("car10"), { scale: 1, x: 0 }, { scale: 1.8, x: -60, duration: 0.5, ease: "power2.inOut", immediateRender: false }, at("moi") - 0.1);
      cam(0, -30, 1.1, at("moi") - 0.1, 0.5);
    """
    return verif(3, "VISIO EN<br>DIRECT", "C’EST MOI QUI DÉCIDE CE QUE JE VEUX VOIR.", illus, js, 'at("voir") + 0.1')


def scene_11():
    css = DRAW_CSS + """
    #§bxs { top: 1060px; }
    """
    hud = title("t11", ["UNE BONNE AFFAIRE", "SE VÉRIFIE"], 330, 104) + title("t11b", ["ELLE NE SE", "DEVINE PAS"], 330, 120) + boxes()
    js = BOX_JS + """
      checked(4);
      tl.fromTo($("bxs"), { scale: 1 }, { scale: 1.08, duration: 0.25, yoyo: true, repeat: 1, immediateRender: true }, 0);
      slam("t11-0", 0.02); slam("t11-1", at("vérifie") - 0.1); stroke("t11", at("vérifie") + 0.15);
      go("t11", { opacity: 0, y: -30 }, at("devine") - 0.3, 0.12, "power2.in");
      slam("t11b-0", at("devine") - 0.25, { s: 1.3 }); slam("t11b-1", at("devine") - 0.05, { s: 1.3 }); stroke("t11b", at("pas") + 0.05);
      cam(0, -10, 1.06, at("devine") - 0.25, 0.4);
    """
    return css, "", hud, js, (540, 800), []


def scene_12():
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


def scene_13():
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


BUILDERS = [scene_01, scene_02, scene_03, scene_04, scene_05, scene_06, scene_07, scene_08, scene_09, scene_10, scene_11, scene_12, scene_13]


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
