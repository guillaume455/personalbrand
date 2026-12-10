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
TAIL = 2.75         # end card after the last word: 2.4 s at x1.15 (2 s card + its build-up)
FPS = 30

# ---------------------------------------------------------------------------------------------------------------------
# The voice, scene by scene, cut into subtitle chunks (2 to 5 words). *word* = key word (orange). ~ glues two tokens
# into one subtitle word (« 10~000 », « voitures~? »). Numbers are spoken « dix mille », « deux mille vingt-six ».
SCENES = [
 dict(id="01-hook", name="12 mètres, une guitare", window=(0, 5), chunks=['*12* mètres de long.', 'En forme de *guitare*.', 'Disparue depuis', 'des *décennies*.']),
 dict(id="02-improbable", name="La plus improbable", window=(5, 10), chunks=['De toutes les voitures', "que j'ai vendues", 'depuis *2010*,', "c'est la plus *improbable*."]),
 dict(id="03-origine", name="Cadillac 1970, Jay Ohrberg", window=(10, 17), chunks=["À l'origine,", 'une *Cadillac*', 'de *1970*,', 'transformée', 'par *Jay~Ohrberg*', 'en hommage', 'à *Elvis~Presley*.']),
 dict(id="04-retrouve", name="Devine où", window=(17, 22), chunks=['Et *devine*', 'où je la retrouve~?', 'En *France*,', 'chez un *collectionneur*.']),
 dict(id="05-epave", name="L'épave", window=(22, 28), chunks=['Elle ne *roule* plus,', 'la peinture tombe', 'en *lambeaux*…', 'mais je décide', "de *l'acheter*."]),
 dict(id="06-medias", name="Tout s'emballe", window=(28, 34), chunks=['Et là,', "tout *s'emballe*.", '*Radio*,', '*télé*,', '*presse*…', 'Plus de *50* journalistes', 'du monde entier', 'me *contactent*.']),
 dict(id="07-appel", name="L'appel des États-Unis", window=(34, 41), chunks=["Jusqu'au jour", 'où je reçois', 'un *appel*', 'des *États-Unis*.', 'Le propriétaire', "d'un *musée*", 'de plus de *2~500* véhicules', "veut me *l'acheter*."]),
 dict(id="08-traversee", name="La traversée", window=(41, 48), chunks=['On conclut la *vente*.', "Elle traverse *l'Atlantique*,", 'elle est entièrement', '*restaurée*', 'et dévoilée', "le jour de *l'anniversaire*", "d'Elvis."]),
 dict(id="09-floride", name="Exposée en Floride", window=(48, 51), chunks=["Aujourd'hui,", 'elle est exposée', 'en *Floride*.']),
 dict(id="10-valeur", name="La valeur", window=(51, 62), chunks=["Dans *l'automobile*,", 'ce qui compte,', "ce n'est pas la voiture", 'que tu *as*.', "C'est la *valeur*", 'que tu sais donner', 'à ce que tu *vends*.', 'Et ça,', "c'est un *métier*."]),
]
SPOKEN_SYL = {'12': 1, '2010': 3, '1970': 6, '50': 2, '2500': 4, 'jayohrberg': 3, 'elvispresley': 4, 'guillaumeherbin': 4}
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


GEN_SPECS = [{'id': '01-hook', 'sfx': [('impact-bass-1', None, 0, 0.0, 0.26), ('whoosh-short', 'forme', 1, -0.15, 0.3), ('impact-bass-2', 'disparue', 1, -0.05, 0.22)], 'shots': [('el-capot1', None, '50% 50%'), ('el-d0300', 'forme', '50% 50%'), ('el-sol-profil', 'disparue', '50% 50%'), ('el-d0287', 'décennies', '50% 50%')], 'items': [('kick', 'EN FORME DE GUITARE', 'guitare', 330, 80, 't'), ('title', 'DISPARUE DEPUIS|DES DÉCENNIES', 'disparue', 300, 92, 't')], 'extra': ('\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n\n    .§bg img, .§vid { filter: saturate(1.08) brightness(1.02) contrast(1.04) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.45) 0%, rgba(10,10,10,0.0) 22%, rgba(10,10,10,0.0) 56%, rgba(10,10,10,0.5) 64%,\n      rgba(10,10,10,0.62) 76%, rgba(10,10,10,0.68) 100%) !important; }\n    .§etq { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§etq span { display: inline-block; padding: 22px 40px 14px; border-radius: 18px; background: ⟦TEXT⟧; color: #0A0A0A;\n      font: 112px/1 ⟦FT⟧, sans-serif; border-bottom: 14px solid ⟦LINE⟧; box-shadow: 0 24px 70px rgba(0,0,0,0.45); }\n    .§etq small { display: block; font: 40px/1.1 ⟦FU⟧, sans-serif; letter-spacing: 0.08em; margin-top: 10px; color: rgba(10,10,10,0.7); }\n    .§md { position: absolute; left: 140px; width: 800px; box-sizing: border-box; padding: 20px 30px 16px 40px; border-radius: 18px;\n      background: ⟦TEXT⟧; color: #0A0A0A; font: 64px/1 ⟦FT⟧, sans-serif; border-left: 16px solid ⟦LINE⟧;\n      box-shadow: 0 18px 50px rgba(0,0,0,0.45); opacity: 0; }\n    .§sw { display: inline-block; opacity: 0; }\n    .§kw { position: absolute; left: 60px; width: 960px; text-align: center; font: 96px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 0 4px rgba(0,0,0,0.9), 0 6px 30px rgba(0,0,0,0.85); }\n    #§g0 { transform-origin: 49% 73%; }\n    .§sub { top: 1010px !important; }\n', '<i class="§fl" id="§fl"></i><div class="§etq" id="§m12" style="top:690px"><span>12 MÈTRES</span></div>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n\n      pre("m12", { opacity: 0, scale: 1.5 }); go("m12", { opacity: 1, scale: 1 }, at("mètres") - 0.08, 0.16, "expo.in"); punch("m12", at("long"), 1.08);\n      hideAt("m12", at("forme") - 0.12); flash(at("disparue") - 0.05);\n')}, {'id': '02-improbable', 'sfx': [('whoosh-short', None, 0, 0.0, 0.25), ('impact-bass-1', 'improbable', 1, -0.05, 0.2)], 'shots': [('el-debout', None, '50% 50%'), ('el-appuye', 'depuis', '50% 50%'), ('el-d0291', 'improbable', '50% 50%')], 'items': [('kick', 'VENDEUR DEPUIS 2010', '2010', 330, 70, 't'), ('title', 'LA PLUS|IMPROBABLE', 'improbable', 300, 110, 't')], 'extra': ('\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n\n    .§bg img, .§vid { filter: saturate(1.08) brightness(1.02) contrast(1.04) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.45) 0%, rgba(10,10,10,0.0) 22%, rgba(10,10,10,0.0) 56%, rgba(10,10,10,0.5) 64%,\n      rgba(10,10,10,0.62) 76%, rgba(10,10,10,0.68) 100%) !important; }\n    .§etq { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§etq span { display: inline-block; padding: 22px 40px 14px; border-radius: 18px; background: ⟦TEXT⟧; color: #0A0A0A;\n      font: 112px/1 ⟦FT⟧, sans-serif; border-bottom: 14px solid ⟦LINE⟧; box-shadow: 0 24px 70px rgba(0,0,0,0.45); }\n    .§etq small { display: block; font: 40px/1.1 ⟦FU⟧, sans-serif; letter-spacing: 0.08em; margin-top: 10px; color: rgba(10,10,10,0.7); }\n    .§md { position: absolute; left: 140px; width: 800px; box-sizing: border-box; padding: 20px 30px 16px 40px; border-radius: 18px;\n      background: ⟦TEXT⟧; color: #0A0A0A; font: 64px/1 ⟦FT⟧, sans-serif; border-left: 16px solid ⟦LINE⟧;\n      box-shadow: 0 18px 50px rgba(0,0,0,0.45); opacity: 0; }\n    .§sw { display: inline-block; opacity: 0; }\n    .§kw { position: absolute; left: 60px; width: 960px; text-align: center; font: 96px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 0 4px rgba(0,0,0,0.9), 0 6px 30px rgba(0,0,0,0.85); }\n', '<i class="§fl" id="§fl"></i>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      flash(at("improbable") - 0.05);\n')}, {'id': '03-origine', 'sfx': [('whoosh-short', 'transformée', 1, -0.15, 0.25), ('pop', 'jayohrberg', 1, -0.05, 0.3), ('impact-bass-2', 'elvispresley', 1, -0.05, 0.22)], 'shots': [('el-vid', None, 7.0), ('el-d0289', '1970', '50% 50%'), ('el-vid', 'transformée', 11.0), ('el-vid', 'jayohrberg', 14.6), ('el-vid', 'hommage', 19.0), ('el-sol-ailerons', 'elvispresley', '50% 50%')], 'items': [('src', 'CADILLAC ELDORADO 1970', 'cadillac', 1140, None, 's'), ('title', 'TRANSFORMÉE PAR|JAY OHRBERG', 'jayohrberg', 300, 96, 't'), ('title', 'EN HOMMAGE À|ELVIS PRESLEY', 'hommage', 300, 100, 't')], 'extra': ('\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n\n    .§bg img, .§vid { filter: saturate(1.08) brightness(1.02) contrast(1.04) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.45) 0%, rgba(10,10,10,0.0) 22%, rgba(10,10,10,0.0) 56%, rgba(10,10,10,0.5) 64%,\n      rgba(10,10,10,0.62) 76%, rgba(10,10,10,0.68) 100%) !important; }\n    .§etq { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§etq span { display: inline-block; padding: 22px 40px 14px; border-radius: 18px; background: ⟦TEXT⟧; color: #0A0A0A;\n      font: 112px/1 ⟦FT⟧, sans-serif; border-bottom: 14px solid ⟦LINE⟧; box-shadow: 0 24px 70px rgba(0,0,0,0.45); }\n    .§etq small { display: block; font: 40px/1.1 ⟦FU⟧, sans-serif; letter-spacing: 0.08em; margin-top: 10px; color: rgba(10,10,10,0.7); }\n    .§md { position: absolute; left: 140px; width: 800px; box-sizing: border-box; padding: 20px 30px 16px 40px; border-radius: 18px;\n      background: ⟦TEXT⟧; color: #0A0A0A; font: 64px/1 ⟦FT⟧, sans-serif; border-left: 16px solid ⟦LINE⟧;\n      box-shadow: 0 18px 50px rgba(0,0,0,0.45); opacity: 0; }\n    .§sw { display: inline-block; opacity: 0; }\n    .§kw { position: absolute; left: 60px; width: 960px; text-align: center; font: 96px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 0 4px rgba(0,0,0,0.9), 0 6px 30px rgba(0,0,0,0.85); }\n', '<i class="§fl" id="§fl"></i>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      flash(at("elvispresley") - 0.05);\n')}, {'id': '04-retrouve', 'sfx': [('pop', 'retrouve', 1, -0.05, 0.3), ('impact-bass-1', 'france', 1, -0.08, 0.24)], 'shots': [('el-hangar', None, '50% 50%')], 'items': [('title', 'EN FRANCE', 'france', 300, 110, 't'), ('kick', 'CHEZ UN COLLECTIONNEUR', 'collectionneur', 440, 64, 'k')], 'extra': ('\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n\n    .§bg img, .§vid { filter: saturate(1.08) brightness(1.02) contrast(1.04) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.45) 0%, rgba(10,10,10,0.0) 22%, rgba(10,10,10,0.0) 56%, rgba(10,10,10,0.5) 64%,\n      rgba(10,10,10,0.62) 76%, rgba(10,10,10,0.68) 100%) !important; }\n    .§etq { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§etq span { display: inline-block; padding: 22px 40px 14px; border-radius: 18px; background: ⟦TEXT⟧; color: #0A0A0A;\n      font: 112px/1 ⟦FT⟧, sans-serif; border-bottom: 14px solid ⟦LINE⟧; box-shadow: 0 24px 70px rgba(0,0,0,0.45); }\n    .§etq small { display: block; font: 40px/1.1 ⟦FU⟧, sans-serif; letter-spacing: 0.08em; margin-top: 10px; color: rgba(10,10,10,0.7); }\n    .§md { position: absolute; left: 140px; width: 800px; box-sizing: border-box; padding: 20px 30px 16px 40px; border-radius: 18px;\n      background: ⟦TEXT⟧; color: #0A0A0A; font: 64px/1 ⟦FT⟧, sans-serif; border-left: 16px solid ⟦LINE⟧;\n      box-shadow: 0 18px 50px rgba(0,0,0,0.45); opacity: 0; }\n    .§sw { display: inline-block; opacity: 0; }\n    .§kw { position: absolute; left: 60px; width: 960px; text-align: center; font: 96px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 0 4px rgba(0,0,0,0.9), 0 6px 30px rgba(0,0,0,0.85); }\n', '<div id="§cream"><i style="left:-180px;top:-160px;width:620px;height:620px"></i><i style="left:760px;top:1380px;width:520px;height:520px"></i></div><div class="§dk" id="§dv" style="top:420px;font-size:92px">DEVINE OÙ<br>JE LA RETROUVE</div><div class="§dk" id="§qm" style="top:690px;font-size:400px;color:#8B7355">?</div><i class="§ul" id="§qul" style="left:390px;top:1110px;width:300px"></i><i class="§fl" id="§fl"></i>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n\n      creamOn(0, 0);\n      pre("dv", { opacity: 0, y: 30 }); go("dv", { opacity: 1, y: 0 }, at("devine") - 0.1, 0.25, "expo.out");\n      pre("qm", { opacity: 0, scale: 2.2, rotation: -12 }); go("qm", { opacity: 1, scale: 1, rotation: 0 }, at("retrouve") - 0.05, 0.2, "back.out(2)");\n      ulIn("qul", at("retrouve") + 0.2);\n      tl.fromTo($("qm"), { y: 0 }, { y: -16, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }, at("retrouve") + 0.25);\n      creamOff(at("france") - 0.08); flash(at("france") - 0.08);\n      ["dv", "qm", "qul"].forEach(function (id) { tl.fromTo($(id), { opacity: 1 }, { opacity: 0, duration: 0.1, immediateRender: false }, at("france") - 0.08); });\n')}, {'id': '05-epave', 'sfx': [('glitch-2', 'lambeaux', 1, 0, 0.1), ('impact-bass-2', "l'acheter", 1, -0.05, 0.26)], 'shots': [('el-vid', None, 4.2), ('el-vid', 'peinture', 9.2), ('el-d0308', 'lambeaux', '50% 50%'), ('el-camion1', 'décide', '50% 50%')], 'items': [('title', 'ELLE NE ROULE PLUS', 'roule', 300, 92, 't'), ('title', 'PEINTURE|EN LAMBEAUX', 'lambeaux', 300, 100, 't'), ('stamp', 'ACHETÉE', "l'acheter", 990, None, 'x')], 'extra': ('\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n\n    .§bg img, .§vid { filter: saturate(1.08) brightness(1.02) contrast(1.04) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.45) 0%, rgba(10,10,10,0.0) 22%, rgba(10,10,10,0.0) 56%, rgba(10,10,10,0.5) 64%,\n      rgba(10,10,10,0.62) 76%, rgba(10,10,10,0.68) 100%) !important; }\n    .§etq { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§etq span { display: inline-block; padding: 22px 40px 14px; border-radius: 18px; background: ⟦TEXT⟧; color: #0A0A0A;\n      font: 112px/1 ⟦FT⟧, sans-serif; border-bottom: 14px solid ⟦LINE⟧; box-shadow: 0 24px 70px rgba(0,0,0,0.45); }\n    .§etq small { display: block; font: 40px/1.1 ⟦FU⟧, sans-serif; letter-spacing: 0.08em; margin-top: 10px; color: rgba(10,10,10,0.7); }\n    .§md { position: absolute; left: 140px; width: 800px; box-sizing: border-box; padding: 20px 30px 16px 40px; border-radius: 18px;\n      background: ⟦TEXT⟧; color: #0A0A0A; font: 64px/1 ⟦FT⟧, sans-serif; border-left: 16px solid ⟦LINE⟧;\n      box-shadow: 0 18px 50px rgba(0,0,0,0.45); opacity: 0; }\n    .§sw { display: inline-block; opacity: 0; }\n    .§kw { position: absolute; left: 60px; width: 960px; text-align: center; font: 96px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 0 4px rgba(0,0,0,0.9), 0 6px 30px rgba(0,0,0,0.85); }\n', '<i class="§fl" id="§fl"></i>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      hideAt("i1", at("décide") - 0.12);\n')}, {'id': '06-medias', 'sfx': [('whoosh-short', "s'emballe", 1, -0.15, 0.3), ('click', 'radio', 1, -0.08, 0.4), ('click', 'télé', 1, -0.08, 0.4), ('click', 'presse', 1, -0.08, 0.4), ('click', 'presse', 1, 0.24, 0.35), ('click', 'presse', 1, 0.44, 0.35), ('impact-bass-1', 'journalistes', 1, 0, 0.24)], 'shots': [('el-sol-34', None, '50% 50%'), ('el-d0290', 'radio', '50% 50%'), ('el-sol-arriere', 'télé', '50% 50%'), ('el-d0293', 'presse', '50% 50%'), ('el-d0295', '50', '50% 50%'), ('el-vid', 'contactent', 24.0)], 'items': [('title', "TOUT S'EMBALLE", "s'emballe", 300, 100, 't')], 'extra': ('\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n\n    .§bg img, .§vid { filter: saturate(1.08) brightness(1.02) contrast(1.04) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.45) 0%, rgba(10,10,10,0.0) 22%, rgba(10,10,10,0.0) 56%, rgba(10,10,10,0.5) 64%,\n      rgba(10,10,10,0.62) 76%, rgba(10,10,10,0.68) 100%) !important; }\n    .§etq { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§etq span { display: inline-block; padding: 22px 40px 14px; border-radius: 18px; background: ⟦TEXT⟧; color: #0A0A0A;\n      font: 112px/1 ⟦FT⟧, sans-serif; border-bottom: 14px solid ⟦LINE⟧; box-shadow: 0 24px 70px rgba(0,0,0,0.45); }\n    .§etq small { display: block; font: 40px/1.1 ⟦FU⟧, sans-serif; letter-spacing: 0.08em; margin-top: 10px; color: rgba(10,10,10,0.7); }\n    .§md { position: absolute; left: 140px; width: 800px; box-sizing: border-box; padding: 20px 30px 16px 40px; border-radius: 18px;\n      background: ⟦TEXT⟧; color: #0A0A0A; font: 64px/1 ⟦FT⟧, sans-serif; border-left: 16px solid ⟦LINE⟧;\n      box-shadow: 0 18px 50px rgba(0,0,0,0.45); opacity: 0; }\n    .§sw { display: inline-block; opacity: 0; }\n    .§kw { position: absolute; left: 60px; width: 960px; text-align: center; font: 96px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 0 4px rgba(0,0,0,0.9), 0 6px 30px rgba(0,0,0,0.85); }\n', '<i class="§fl" id="§fl"></i><div class="§md" id="§n0" style="top:430px">LE PARISIEN</div><div class="§md" id="§n1" style="top:558px">LE FIGARO</div><div class="§md" id="§n2" style="top:686px">L\'ARGUS</div><div class="§md" id="§n3" style="top:814px">AUTO PLUS</div><div class="§md" id="§n4" style="top:942px">CARADISIAC</div><div class="§etq" id="§j50" style="top:430px"><span style="font-size:230px;padding:26px 56px 16px">+<b id="§v50" style="font-weight:inherit">0</b><small>JOURNALISTES</small></span></div><div class="§gkick" id="§mde" style="top:860px;font-size:60px">DU MONDE ENTIER</div>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      pre("n0", { opacity: 0, x: -200, rotation: -3 });\n      go("n0", { opacity: 1, x: 0, rotation: -1.5 }, at("radio") - 0.1, 0.2, "expo.out");\n      pre("n1", { opacity: 0, x: 200, rotation: 3 });\n      go("n1", { opacity: 1, x: 0, rotation: 1.5 }, at("télé") - 0.1, 0.2, "expo.out");\n      pre("n2", { opacity: 0, x: -200, rotation: -3 });\n      go("n2", { opacity: 1, x: 0, rotation: -1.5 }, at("presse") - 0.1, 0.2, "expo.out");\n      pre("n3", { opacity: 0, x: 200, rotation: 3 });\n      go("n3", { opacity: 1, x: 0, rotation: 1.5 }, at("presse") + 0.22, 0.2, "expo.out");\n      pre("n4", { opacity: 0, x: -200, rotation: -3 });\n      go("n4", { opacity: 1, x: 0, rotation: -1.5 }, at("presse") + 0.42, 0.2, "expo.out");\n\n      var out6 = at("50") - 0.35;\n      for (var i = 0; i < 5; i++) tl.fromTo($("n" + i), { opacity: 1, y: 0 }, { opacity: 0, y: -80, duration: 0.18, immediateRender: false }, out6 + i * 0.02);\n      pre("j50", { opacity: 0, scale: 1.6 }); go("j50", { opacity: 1, scale: 1 }, out6 + 0.1, 0.18, "expo.in");\n      roll("v50", 0, 50, out6 + 0.15, Math.max(0.5, at("journalistes") - out6), null); flash(at("journalistes") + 0.1);\n      punch("j50", at("journalistes") + 0.1, 1.08);\n      pre("mde", { opacity: 0, y: 24 }); go("mde", { opacity: 1, y: 0 }, at("monde") - 0.1, 0.22, "expo.out");\n      hideAt("i0", at("radio") - 0.15);\n')}, {'id': '07-appel', 'sfx': [('notification', 'appel', 1, -0.1, 0.35), ('notification', 'états-unis', 1, 0, 0.25), ('whoosh-short', 'musée', 1, -0.2, 0.25), ('sparkle', 'véhicules', 1, 0, 0.25), ('impact-bass-2', "l'acheter", 1, -0.05, 0.24)], 'shots': [('el-d0292', None, '50% 50%'), ('el-vid', 'appel', 0.4)], 'items': [], 'extra': ('\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n\n    .§bg img, .§vid { filter: saturate(1.08) brightness(1.02) contrast(1.04) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.45) 0%, rgba(10,10,10,0.0) 22%, rgba(10,10,10,0.0) 56%, rgba(10,10,10,0.5) 64%,\n      rgba(10,10,10,0.62) 76%, rgba(10,10,10,0.68) 100%) !important; }\n    .§etq { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§etq span { display: inline-block; padding: 22px 40px 14px; border-radius: 18px; background: ⟦TEXT⟧; color: #0A0A0A;\n      font: 112px/1 ⟦FT⟧, sans-serif; border-bottom: 14px solid ⟦LINE⟧; box-shadow: 0 24px 70px rgba(0,0,0,0.45); }\n    .§etq small { display: block; font: 40px/1.1 ⟦FU⟧, sans-serif; letter-spacing: 0.08em; margin-top: 10px; color: rgba(10,10,10,0.7); }\n    .§md { position: absolute; left: 140px; width: 800px; box-sizing: border-box; padding: 20px 30px 16px 40px; border-radius: 18px;\n      background: ⟦TEXT⟧; color: #0A0A0A; font: 64px/1 ⟦FT⟧, sans-serif; border-left: 16px solid ⟦LINE⟧;\n      box-shadow: 0 18px 50px rgba(0,0,0,0.45); opacity: 0; }\n    .§sw { display: inline-block; opacity: 0; }\n    .§kw { position: absolute; left: 60px; width: 960px; text-align: center; font: 96px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 0 4px rgba(0,0,0,0.9), 0 6px 30px rgba(0,0,0,0.85); }\n\n    .§call { position: absolute; left: 150px; top: 380px; width: 780px; box-sizing: border-box; padding: 44px 40px 46px; border-radius: 48px;\n      background: ⟦TEXT⟧; text-align: center; box-shadow: 0 30px 90px rgba(0,0,0,0.55); border-bottom: 14px solid ⟦LINE⟧; opacity: 0; }\n    .§call .§cl { font: 36px/1 ⟦FU⟧, sans-serif; letter-spacing: 0.14em; color: rgba(10,10,10,0.6); }\n    .§call .§cu { margin-top: 26px; font: 104px/1 ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; }\n    .§ring { position: relative; width: 190px; height: 190px; margin: 34px auto 0; }\n    .§ring i { position: absolute; inset: 0; border-radius: 50%; border: 6px solid ⟦LINE⟧; opacity: 0; }\n    .§ring b { position: absolute; inset: 30px; border-radius: 50%; background: ⟦LINE⟧; }\n    .§ring svg { position: absolute; left: 55px; top: 55px; width: 80px; height: 80px; fill: ⟦TEXT⟧; }\n', '<i class="§fl" id="§fl"></i><div class="§call" id="§call"><div class="§cl">APPEL ENTRANT</div><div class="§cu" id="§cu">ÉTATS-UNIS</div><div class="§ring" id="§rg"><i id="§r1"></i><i id="§r2"></i><b></b><svg viewBox="0 0 140 140"><path d="M38 30 L56 30 L64 52 L54 60 C60 74 70 84 84 90 L92 80 L114 88 L114 106 C114 112 108 116 100 116 C62 112 32 82 28 44 C28 36 32 30 38 30 Z"/></svg></div></div><div id="§cream"><i style="left:-180px;top:-160px;width:620px;height:620px"></i><i style="left:760px;top:1380px;width:520px;height:520px"></i></div><div class="§dk" id="§mu" style="top:380px;font-size:66px">UN MUSÉE DE PLUS DE</div><div class="§dk" id="§k25" style="top:500px;font-size:250px"><span id="§v25">0</span></div><i class="§ul" id="§kul" style="left:190px;top:780px;width:700px"></i><div class="§dk" id="§veh" style="top:830px;font-size:104px">VÉHICULES</div><div class="§stp" id="§ach" style="top:1000px"><span style="font-size:84px">VEUT L\'ACHETER</span></div>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n\n      pre("call", { opacity: 0, y: 60, scale: 0.9 }); go("call", { opacity: 1, y: 0, scale: 1 }, at("appel") - 0.15, 0.25, "back.out(1.8)");\n      tl.fromTo($("call"), { rotation: 0 }, { rotation: 2, duration: 0.06, yoyo: true, repeat: 9, ease: "sine.inOut", immediateRender: false }, at("appel") + 0.1);\n      ["r1", "r2"].forEach(function (id, j) {\n        for (var k = 0; k < 4; k++) tl.fromTo($(id), { opacity: 0.9, scale: 1 }, { opacity: 0, scale: 1.7, duration: 0.6, ease: "power1.out", immediateRender: false },\n          at("appel") + j * 0.3 + k * 0.6);\n      });\n      pre("cu", { opacity: 0, y: 20 }); go("cu", { opacity: 1, y: 0 }, at("états-unis") - 0.1, 0.22, "expo.out"); punch("cu", at("états-unis") + 0.2, 1.1);\n      var c7 = at("propriétaire") - 0.15;\n      tl.fromTo($("call"), { opacity: 1 }, { opacity: 0, duration: 0.12, immediateRender: false }, c7);\n      creamOn(at("musée") - 0.2);\n      pre("mu", { opacity: 0, y: 24 }); go("mu", { opacity: 1, y: 0 }, at("musée") - 0.1, 0.22, "expo.out");\n      tl.set($("k25"), { opacity: 1 }, at("plus") - 0.05);\n      roll("v25", 0, 2500, at("plus") - 0.05, Math.max(0.6, at("véhicules") - at("plus")), function (v) { return v >= 1000 ? Math.floor(v / 1000) + "\u202f" + ("00" + (v % 1000)).slice(-3) : "" + v; });\n      ulIn("kul", at("véhicules") - 0.05); flash(at("véhicules"));\n      pre("veh", { opacity: 0, y: 24 }); go("veh", { opacity: 1, y: 0 }, at("véhicules") - 0.05, 0.22, "expo.out");\n      pre("ach", { opacity: 0, scale: 2 }); go("ach", { opacity: 1, scale: 1 }, at("l\'acheter") - 0.08, 0.16, "expo.in"); shake("ach", at("l\'acheter") + 0.08);\n')}, {'id': '08-traversee', 'sfx': [('impact-bass-1', 'vente', 1, -0.05, 0.2), ('whoosh-cinematic', "l'atlantique", 1, -0.5, 0.22), ('pop', 'entièrement', 1, -0.1, 0.3), ('sparkle', 'restaurée', 1, -0.1, 0.3)], 'shots': [('el-camion2', None, '50% 50%'), ('el-d0306', 'entièrement', '50% 50%'), ('el-apres', 'restaurée', '50% 50%')], 'items': [('title', 'VENDUE', 'vente', 300, 120, 't'), ('kick', "DÉVOILÉE LE JOUR<br>DE L'ANNIVERSAIRE D'ELVIS", "l'anniversaire", 280, 62, 'k')], 'extra': ('\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n\n    .§bg img, .§vid { filter: saturate(1.08) brightness(1.02) contrast(1.04) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.45) 0%, rgba(10,10,10,0.0) 22%, rgba(10,10,10,0.0) 56%, rgba(10,10,10,0.5) 64%,\n      rgba(10,10,10,0.62) 76%, rgba(10,10,10,0.68) 100%) !important; }\n    .§etq { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§etq span { display: inline-block; padding: 22px 40px 14px; border-radius: 18px; background: ⟦TEXT⟧; color: #0A0A0A;\n      font: 112px/1 ⟦FT⟧, sans-serif; border-bottom: 14px solid ⟦LINE⟧; box-shadow: 0 24px 70px rgba(0,0,0,0.45); }\n    .§etq small { display: block; font: 40px/1.1 ⟦FU⟧, sans-serif; letter-spacing: 0.08em; margin-top: 10px; color: rgba(10,10,10,0.7); }\n    .§md { position: absolute; left: 140px; width: 800px; box-sizing: border-box; padding: 20px 30px 16px 40px; border-radius: 18px;\n      background: ⟦TEXT⟧; color: #0A0A0A; font: 64px/1 ⟦FT⟧, sans-serif; border-left: 16px solid ⟦LINE⟧;\n      box-shadow: 0 18px 50px rgba(0,0,0,0.45); opacity: 0; }\n    .§sw { display: inline-block; opacity: 0; }\n    .§kw { position: absolute; left: 60px; width: 960px; text-align: center; font: 96px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 0 4px rgba(0,0,0,0.9), 0 6px 30px rgba(0,0,0,0.85); }\n\n    #§map { position: absolute; left: 0; top: 330px; width: 1080px; height: 820px; overflow: visible; opacity: 0; }\n    #§map text { font-family: ⟦FT⟧, sans-serif; fill: #0A0A0A; }\n    .§ba { position: absolute; left: 0; top: 260px; width: 1080px; text-align: center; opacity: 0; }\n    .§ba span { display: inline-block; padding: 16px 36px 10px; border-radius: 14px; background: ⟦TEXT⟧; color: #0A0A0A; font: 76px/1 ⟦FT⟧, sans-serif;\n      border-bottom: 12px solid ⟦LINE⟧; box-shadow: 0 20px 60px rgba(0,0,0,0.45); }\n', '<i class="§fl" id="§fl"></i><div class="§ba" id="§av"><span>AVANT</span></div><div class="§ba" id="§ap"><span>APRÈS</span></div><div id="§cream"><i style="left:-180px;top:-160px;width:620px;height:620px"></i><i style="left:760px;top:1380px;width:520px;height:520px"></i></div><svg id="§map" viewBox="0 0 1080 820"><text x="540" y="470" text-anchor="middle" font-size="58" style="fill:rgba(10,10,10,0.35);letter-spacing:0.2em">ATLANTIQUE</text><path id="§rt" d="M840 360 C 720 120, 330 160, 220 560" fill="none" stroke="#8B7355" stroke-width="12" stroke-linecap="round" stroke-dasharray="1200" stroke-dashoffset="1200"/><g id="§pf"><circle cx="840" cy="360" r="26" fill="#0A0A0A"/><text x="840" y="440" text-anchor="middle" font-size="64">FRANCE</text></g><g id="§pu"><circle cx="220" cy="560" r="30" fill="#8B7355"/><circle id="§pr" cx="220" cy="560" r="30" fill="none" stroke="#8B7355" stroke-width="6"/><text x="220" y="650" text-anchor="middle" font-size="64">FLORIDE</text></g><circle id="§dot" r="16" fill="#0A0A0A"/></svg>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n\n      var m0 = at("l\'atlantique") - 0.5, m1 = at("entièrement") - 0.08;\n      creamOn(m0); tl.set($("map"), { opacity: 1 }, m0);\n      tl.set($("pu"), { opacity: 0 }, 0); tl.set($("dot"), { opacity: 0 }, 0);\n      tl.fromTo($("pf"), { opacity: 0, scale: 0.4, svgOrigin: "840 360" }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }, m0);\n      tl.fromTo($("rt"), { strokeDashoffset: 1200 }, { strokeDashoffset: 0, duration: Math.max(0.6, m1 - m0 - 0.45), ease: "power2.inOut", immediateRender: false }, m0 + 0.15);\n      var RP = { p: 0 };\n      function bz(t, a, b, c, d) { var u = 1 - t; return u * u * u * a + 3 * u * u * t * b + 3 * u * t * t * c + t * t * t * d; }\n      tl.set($("dot"), { opacity: 1 }, m0 + 0.15);\n      tl.fromTo(RP, { p: 0 }, { p: 1, duration: Math.max(0.6, m1 - m0 - 0.45), ease: "power2.inOut", immediateRender: false,\n        onUpdate: function () { $("dot").setAttribute("cx", bz(RP.p, 840, 720, 330, 220)); $("dot").setAttribute("cy", bz(RP.p, 360, 120, 160, 560)); } }, m0 + 0.15);\n      tl.fromTo($("pu"), { opacity: 0, scale: 0.4, svgOrigin: "220 560" }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }, m1 - 0.3);\n      tl.fromTo($("pr"), { opacity: 0.9, scale: 1, svgOrigin: "220 560" }, { opacity: 0, scale: 2.4, duration: 0.5, immediateRender: false }, m1 - 0.25);\n      creamOff(m1); tl.fromTo($("map"), { opacity: 1 }, { opacity: 0, duration: 0.1, immediateRender: false }, m1);\n      pre("av", { opacity: 0, scale: 1.4 }); go("av", { opacity: 1, scale: 1 }, m1, 0.14, "expo.in");\n      hideAt("av", at("restaurée") - 0.1); flash(at("restaurée") - 0.1);\n      pre("ap", { opacity: 0, scale: 1.4 }); go("ap", { opacity: 1, scale: 1 }, at("restaurée") - 0.1, 0.14, "expo.in"); shake("ap", at("restaurée") + 0.05);\n      hideAt("ap", at("l\'anniversaire") - 0.15);\n      hideAt("i0", at("l\'atlantique") - 0.5);\n')}, {'id': '09-floride', 'sfx': [('whoosh-short', None, 0, 0.0, 0.25), ('impact-bass-2', 'floride', 1, -0.05, 0.22)], 'shots': [('el-musee', None, '50% 50%')], 'items': [('title', 'EXPOSÉE|EN FLORIDE', 'exposée', 300, 104, 't'), ('src', 'ORLANDO AUTO MUSEUM', 'floride', 560, None, 's')], 'extra': ('\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n\n    .§bg img, .§vid { filter: saturate(1.08) brightness(1.02) contrast(1.04) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.45) 0%, rgba(10,10,10,0.0) 22%, rgba(10,10,10,0.0) 56%, rgba(10,10,10,0.5) 64%,\n      rgba(10,10,10,0.62) 76%, rgba(10,10,10,0.68) 100%) !important; }\n    .§etq { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§etq span { display: inline-block; padding: 22px 40px 14px; border-radius: 18px; background: ⟦TEXT⟧; color: #0A0A0A;\n      font: 112px/1 ⟦FT⟧, sans-serif; border-bottom: 14px solid ⟦LINE⟧; box-shadow: 0 24px 70px rgba(0,0,0,0.45); }\n    .§etq small { display: block; font: 40px/1.1 ⟦FU⟧, sans-serif; letter-spacing: 0.08em; margin-top: 10px; color: rgba(10,10,10,0.7); }\n    .§md { position: absolute; left: 140px; width: 800px; box-sizing: border-box; padding: 20px 30px 16px 40px; border-radius: 18px;\n      background: ⟦TEXT⟧; color: #0A0A0A; font: 64px/1 ⟦FT⟧, sans-serif; border-left: 16px solid ⟦LINE⟧;\n      box-shadow: 0 18px 50px rgba(0,0,0,0.45); opacity: 0; }\n    .§sw { display: inline-block; opacity: 0; }\n    .§kw { position: absolute; left: 60px; width: 960px; text-align: center; font: 96px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 0 4px rgba(0,0,0,0.9), 0 6px 30px rgba(0,0,0,0.85); }\n    .§gsrc { font-size: 46px !important; }\n', '<i class="§fl" id="§fl"></i>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      flash(at("floride") - 0.05);\n')}, {'id': '10-valeur', 'sfx': [('whoosh-cinematic', None, 0, 0.0, 0.2), ('impact-bass-1', 'valeur', 1, -0.05, 0.22), ('impact-bass-2', 'métier', 1, -0.05, 0.28), ('whoosh-short', 'métier', 1, 0.7, 0.25)], 'shots': [('el-flou', None, '50% 50%'), ('el-flou-serre', 'valeur', '50% 50%')], 'items': [], 'extra': ('\n    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }\n    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }\n    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }\n    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;\n      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }\n    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;\n      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }\n    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }\n    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }\n    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;\n      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }\n    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);\n      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }\n    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; }\n    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }\n    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }\n    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }\n    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;\n      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }\n    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;\n      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }\n\n    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }\n    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,\n      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }\n    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }\n    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;\n      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }\n    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }\n    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }\n    .§br { color: ⟦LINE⟧; }\n    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }\n    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;\n      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }\n    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;\n      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }\n    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;\n      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }\n\n    .§bg img, .§vid { filter: saturate(1.08) brightness(1.02) contrast(1.04) !important; }\n    .§veil { background: linear-gradient(rgba(10,10,10,0.45) 0%, rgba(10,10,10,0.0) 22%, rgba(10,10,10,0.0) 56%, rgba(10,10,10,0.5) 64%,\n      rgba(10,10,10,0.62) 76%, rgba(10,10,10,0.68) 100%) !important; }\n    .§etq { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }\n    .§etq span { display: inline-block; padding: 22px 40px 14px; border-radius: 18px; background: ⟦TEXT⟧; color: #0A0A0A;\n      font: 112px/1 ⟦FT⟧, sans-serif; border-bottom: 14px solid ⟦LINE⟧; box-shadow: 0 24px 70px rgba(0,0,0,0.45); }\n    .§etq small { display: block; font: 40px/1.1 ⟦FU⟧, sans-serif; letter-spacing: 0.08em; margin-top: 10px; color: rgba(10,10,10,0.7); }\n    .§md { position: absolute; left: 140px; width: 800px; box-sizing: border-box; padding: 20px 30px 16px 40px; border-radius: 18px;\n      background: ⟦TEXT⟧; color: #0A0A0A; font: 64px/1 ⟦FT⟧, sans-serif; border-left: 16px solid ⟦LINE⟧;\n      box-shadow: 0 18px 50px rgba(0,0,0,0.45); opacity: 0; }\n    .§sw { display: inline-block; opacity: 0; }\n    .§kw { position: absolute; left: 60px; width: 960px; text-align: center; font: 96px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;\n      text-shadow: 0 0 4px rgba(0,0,0,0.9), 0 6px 30px rgba(0,0,0,0.85); }\n', '<div class="§kw" id="§w0" style="top:300px;font-size:84px"><span class="§sw" id="§x0">DANS</span> <span class="§sw" id="§x1" style="border-bottom:12px solid #8B7355;padding-bottom:2px">L\'AUTOMOBILE,</span> <span class="§sw" id="§x2">CE</span> <span class="§sw" id="§x3">QUI</span> <span class="§sw" id="§x4">COMPTE,</span> <span class="§sw" id="§x5">CE</span> <span class="§sw" id="§x6">N\'EST</span> <span class="§sw" id="§x7">PAS</span> <span class="§sw" id="§x8">LA</span> <span class="§sw" id="§x9">VOITURE</span> <span class="§sw" id="§x10">QUE</span> <span class="§sw" id="§x11">TU</span> <span class="§sw" id="§x12" style="border-bottom:12px solid #8B7355;padding-bottom:2px">AS.</span> </div><div class="§kw" id="§w1" style="top:300px;font-size:100px"><span class="§sw" id="§x13">C\'EST</span> <span class="§sw" id="§x14">LA</span> <span class="§sw" id="§x15" style="border-bottom:12px solid #8B7355;padding-bottom:2px">VALEUR</span> <span class="§sw" id="§x16">QUE</span> <span class="§sw" id="§x17">TU</span> <span class="§sw" id="§x18">SAIS</span> <span class="§sw" id="§x19">DONNER</span> <span class="§sw" id="§x20">À</span> <span class="§sw" id="§x21">CE</span> <span class="§sw" id="§x22">QUE</span> <span class="§sw" id="§x23">TU</span> <span class="§sw" id="§x24" style="border-bottom:12px solid #8B7355;padding-bottom:2px">VENDS.</span> </div><div class="§kw" id="§w2" style="top:380px;font-size:130px"><span class="§sw" id="§x25">ET</span> <span class="§sw" id="§x26">ÇA,</span> <span class="§sw" id="§x27">C\'EST</span> <span class="§sw" id="§x28">UN</span> <span class="§sw" id="§x29" style="border-bottom:12px solid #8B7355;padding-bottom:2px">MÉTIER.</span> </div><i class="§fl" id="§fl"></i><div id="§cream"><i style="left:-180px;top:-160px;width:620px;height:620px"></i><i style="left:760px;top:1380px;width:520px;height:520px"></i></div><img id="§logo" src="assets/img/charte-logo-dk.svg" style="position:absolute;left:330px;top:330px;width:420px;opacity:0"><div class="§dk" id="§gh" style="top:690px;font-size:92px">GUILLAUME HERBIN</div><div class="§dk" id="§fd" style="top:800px;font-size:44px;font-family:⟦FU⟧,sans-serif;letter-spacing:0.06em">FONDATEUR DU PROGRAMME FORGE</div><i class="§ul" id="§eul" style="left:340px;top:890px;width:400px"></i><div class="§dk" id="§cta" style="top:950px;font-size:62px;line-height:1.12">ABONNE-TOI POUR<br>APPRENDRE LE <span class="§br">MÉTIER</span></div>', '\n      function typeIn(id, t0, t1) {\n        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;\n        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));\n      }\n      function strikeIn(id, t) {\n        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));\n      }\n      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }\n      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }\n      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }\n      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }\n\n      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }\n\n      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }\n      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);\n        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }\n      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }\n      function roll(id, a, b, t, d, fmt) { var o = { v: a };\n        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,\n          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }\n      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }\n      pre("x0", { opacity: 0, y: 30 }); go("x0", { opacity: 1, y: 0 }, at("dans", 1) - 0.06, 0.16, "expo.out");\n      pre("x1", { opacity: 0, y: 30 }); go("x1", { opacity: 1, y: 0 }, at("l\'automobile", 1) - 0.06, 0.16, "expo.out");\n      pre("x2", { opacity: 0, y: 30 }); go("x2", { opacity: 1, y: 0 }, at("ce", 1) - 0.06, 0.16, "expo.out");\n      pre("x3", { opacity: 0, y: 30 }); go("x3", { opacity: 1, y: 0 }, at("qui", 1) - 0.06, 0.16, "expo.out");\n      pre("x4", { opacity: 0, y: 30 }); go("x4", { opacity: 1, y: 0 }, at("compte", 1) - 0.06, 0.16, "expo.out");\n      pre("x5", { opacity: 0, y: 30 }); go("x5", { opacity: 1, y: 0 }, at("ce", 2) - 0.06, 0.16, "expo.out");\n      pre("x6", { opacity: 0, y: 30 }); go("x6", { opacity: 1, y: 0 }, at("n\'est", 1) - 0.06, 0.16, "expo.out");\n      pre("x7", { opacity: 0, y: 30 }); go("x7", { opacity: 1, y: 0 }, at("pas", 1) - 0.06, 0.16, "expo.out");\n      pre("x8", { opacity: 0, y: 30 }); go("x8", { opacity: 1, y: 0 }, at("la", 1) - 0.06, 0.16, "expo.out");\n      pre("x9", { opacity: 0, y: 30 }); go("x9", { opacity: 1, y: 0 }, at("voiture", 1) - 0.06, 0.16, "expo.out");\n      pre("x10", { opacity: 0, y: 30 }); go("x10", { opacity: 1, y: 0 }, at("que", 1) - 0.06, 0.16, "expo.out");\n      pre("x11", { opacity: 0, y: 30 }); go("x11", { opacity: 1, y: 0 }, at("tu", 1) - 0.06, 0.16, "expo.out");\n      pre("x12", { opacity: 0, y: 30 }); go("x12", { opacity: 1, y: 0 }, at("as", 1) - 0.06, 0.16, "expo.out");\n      tl.fromTo($("w0"), { opacity: 1 }, { opacity: 0, duration: 0.12, immediateRender: false }, at("c\'est", 1) - 0.2);\n      pre("x13", { opacity: 0, y: 30 }); go("x13", { opacity: 1, y: 0 }, at("c\'est", 1) - 0.06, 0.16, "expo.out");\n      pre("x14", { opacity: 0, y: 30 }); go("x14", { opacity: 1, y: 0 }, at("la", 2) - 0.06, 0.16, "expo.out");\n      pre("x15", { opacity: 0, y: 30 }); go("x15", { opacity: 1, y: 0 }, at("valeur", 1) - 0.06, 0.16, "expo.out");\n      pre("x16", { opacity: 0, y: 30 }); go("x16", { opacity: 1, y: 0 }, at("que", 2) - 0.06, 0.16, "expo.out");\n      pre("x17", { opacity: 0, y: 30 }); go("x17", { opacity: 1, y: 0 }, at("tu", 2) - 0.06, 0.16, "expo.out");\n      pre("x18", { opacity: 0, y: 30 }); go("x18", { opacity: 1, y: 0 }, at("sais", 1) - 0.06, 0.16, "expo.out");\n      pre("x19", { opacity: 0, y: 30 }); go("x19", { opacity: 1, y: 0 }, at("donner", 1) - 0.06, 0.16, "expo.out");\n      pre("x20", { opacity: 0, y: 30 }); go("x20", { opacity: 1, y: 0 }, at("à", 1) - 0.06, 0.16, "expo.out");\n      pre("x21", { opacity: 0, y: 30 }); go("x21", { opacity: 1, y: 0 }, at("ce", 3) - 0.06, 0.16, "expo.out");\n      pre("x22", { opacity: 0, y: 30 }); go("x22", { opacity: 1, y: 0 }, at("que", 3) - 0.06, 0.16, "expo.out");\n      pre("x23", { opacity: 0, y: 30 }); go("x23", { opacity: 1, y: 0 }, at("tu", 3) - 0.06, 0.16, "expo.out");\n      pre("x24", { opacity: 0, y: 30 }); go("x24", { opacity: 1, y: 0 }, at("vends", 1) - 0.06, 0.16, "expo.out");\n      tl.fromTo($("w1"), { opacity: 1 }, { opacity: 0, duration: 0.12, immediateRender: false }, at("et", 1) - 0.2);\n      pre("x25", { opacity: 0, y: 30 }); go("x25", { opacity: 1, y: 0 }, at("et", 1) - 0.06, 0.16, "expo.out");\n      pre("x26", { opacity: 0, y: 30 }); go("x26", { opacity: 1, y: 0 }, at("ça", 1) - 0.06, 0.16, "expo.out");\n      pre("x27", { opacity: 0, y: 30 }); go("x27", { opacity: 1, y: 0 }, at("c\'est", 2) - 0.06, 0.16, "expo.out");\n      pre("x28", { opacity: 0, y: 30 }); go("x28", { opacity: 1, y: 0 }, at("un", 1) - 0.06, 0.16, "expo.out");\n      pre("x29", { opacity: 0, y: 30 }); go("x29", { opacity: 1, y: 0 }, at("métier", 1) - 0.06, 0.16, "expo.out");\n\n      flash(at("métier") - 0.02);\n      var e0 = atEnd("métier") + 0.35;\n      creamOn(e0, 0.22); tl.set(root.querySelectorAll(".sub-chunk"), { opacity: 0 }, e0 + 0.1);\n      tl.fromTo($("w2"), { opacity: 1 }, { opacity: 0, duration: 0.15, immediateRender: false }, e0);\n      pre("logo", { opacity: 0, y: -24 }); go("logo", { opacity: 1, y: 0 }, e0 + 0.1, 0.35, "expo.out");\n      pre("gh", { opacity: 0, y: 24 }); go("gh", { opacity: 1, y: 0 }, e0 + 0.25, 0.3, "expo.out");\n      pre("fd", { opacity: 0 }); go("fd", { opacity: 1 }, e0 + 0.4, 0.3);\n      ulIn("eul", e0 + 0.5);\n      pre("cta", { opacity: 0, scale: 1.2 }); go("cta", { opacity: 1, scale: 1 }, e0 + 0.65, 0.25, "expo.out");\n')}]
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
