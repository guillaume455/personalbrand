# Reel « la voiture guitare d'Elvis, vendue à un musée américain » (FORGE). L'image réelle d'abord, le texte ensuite.
# Matière : banque/elvis (copie de programme-forge/visuels/elvis), préparée en plans verticaux couleur par forge/make_elvis.py
# (banque/forge/el-*.jpg et el-vid.mp4, dont chaque plan prend un passage différent). Aucune photo montrée deux fois.
# Charte : photos en couleur sans voile lourd ; crème dominante avec filet bronze sur ce qui doit arrêter le pouce ;
# sous-titres sur toute la durée, hors des zones de l'interface Instagram ; logo seulement sur le carton final (2 s sans voix).
import os, re
exec(open("forge/specs/verites.py").read())
IMAGES = []
SPOKEN_SYL = {"12": 1, "2010": 3, "1970": 6, "50": 2, "2500": 4, "jayohrberg": 3, "elvispresley": 4}

EL = """
    .§bg img, .§vid { filter: saturate(1.08) brightness(1.02) contrast(1.04) !important; }
    .§veil { background: linear-gradient(rgba(10,10,10,0.45) 0%, rgba(10,10,10,0.0) 22%, rgba(10,10,10,0.0) 56%, rgba(10,10,10,0.5) 64%,
      rgba(10,10,10,0.62) 76%, rgba(10,10,10,0.68) 100%) !important; }
    .§etq { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }
    .§etq span { display: inline-block; padding: 22px 40px 14px; border-radius: 18px; background: ⟦TEXT⟧; color: #0A0A0A;
      font: 112px/1 ⟦FT⟧, sans-serif; border-bottom: 14px solid ⟦LINE⟧; box-shadow: 0 24px 70px rgba(0,0,0,0.45); }
    .§etq small { display: block; font: 40px/1.1 ⟦FU⟧, sans-serif; letter-spacing: 0.08em; margin-top: 10px; color: rgba(10,10,10,0.7); }
    .§md { position: absolute; left: 140px; width: 800px; box-sizing: border-box; padding: 20px 30px 16px 40px; border-radius: 18px;
      background: ⟦TEXT⟧; color: #0A0A0A; font: 64px/1 ⟦FT⟧, sans-serif; border-left: 16px solid ⟦LINE⟧;
      box-shadow: 0 18px 50px rgba(0,0,0,0.45); opacity: 0; }
    .§sw { display: inline-block; opacity: 0; }
    .§kw { position: absolute; left: 60px; width: 960px; text-align: center; font: 96px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;
      text-shadow: 0 0 4px rgba(0,0,0,0.9), 0 6px 30px rgba(0,0,0,0.85); }
"""
ELC = V + EL


# ---- 1 : zoom lent vers la plaque 1-ELVIS dès la première image, puis 12 MÈTRES sur une étiquette crème à filet bronze
S1_CSS = "    #§g0 { transform-origin: 49% 73%; }\n    .§sub { top: 1010px !important; }\n"
S1_HUD = FL + '<div class="§etq" id="§m12" style="top:690px"><span>12 MÈTRES</span></div>'
S1_JS = VJS + """
      pre("m12", { opacity: 0, scale: 1.5 }); go("m12", { opacity: 1, scale: 1 }, at("mètres") - 0.08, 0.16, "expo.in"); punch("m12", at("long"), 1.08);
      hideAt("m12", at("forme") - 0.12); flash(at("disparue") - 0.05);
"""

# ---- 4 : la question sur crème (temps de pause), puis la vraie image sous abri
S4_HUD = (CREAM + '<div class="§dk" id="§dv" style="top:420px;font-size:92px">DEVINE OÙ<br>JE LA RETROUVE</div>'
          '<div class="§dk" id="§qm" style="top:690px;font-size:400px;color:#8B7355">?</div>'
          '<i class="§ul" id="§qul" style="left:390px;top:1110px;width:300px"></i>' + FL)
S4_JS = VJS + """
      creamOn(0, 0);
      pre("dv", { opacity: 0, y: 30 }); go("dv", { opacity: 1, y: 0 }, at("devine") - 0.1, 0.25, "expo.out");
      pre("qm", { opacity: 0, scale: 2.2, rotation: -12 }); go("qm", { opacity: 1, scale: 1, rotation: 0 }, at("retrouve") - 0.05, 0.2, "back.out(2)");
      ulIn("qul", at("retrouve") + 0.2);
      tl.fromTo($("qm"), { y: 0 }, { y: -16, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }, at("retrouve") + 0.25);
      creamOff(at("france") - 0.08); flash(at("france") - 0.08);
      ["dv", "qm", "qul"].forEach(function (id) { tl.fromTo($(id), { opacity: 1 }, { opacity: 0, duration: 0.1, immediateRender: false }, at("france") - 0.08); });
"""

# ---- 6 : les noms de journaux en texte, empilés de plus en plus vite, puis compteur jusqu'à 50
MEDIA = [("LE PARISIEN", 'at("radio") - 0.1'), ("LE FIGARO", 'at("télé") - 0.1'), ("L'ARGUS", 'at("presse") - 0.1'),
         ("AUTO PLUS", 'at("presse") + 0.22'), ("CARADISIAC", 'at("presse") + 0.42')]
S6_HUD = (FL + "".join(f'<div class="§md" id="§n{i}" style="top:{430 + i * 128}px">{t}</div>' for i, (t, _) in enumerate(MEDIA))
          + '<div class="§etq" id="§j50" style="top:430px"><span style="font-size:230px;padding:26px 56px 16px">+<b id="§v50" style="font-weight:inherit">0</b>'
          '<small>JOURNALISTES</small></span></div>'
          '<div class="§gkick" id="§mde" style="top:860px;font-size:60px">DU MONDE ENTIER</div>')
S6_JS = VJS + "".join(f"""      pre("n{i}", {{ opacity: 0, x: {-200 if i % 2 == 0 else 200}, rotation: {-3 if i % 2 == 0 else 3} }});
      go("n{i}", {{ opacity: 1, x: 0, rotation: {-1.5 if i % 2 == 0 else 1.5} }}, {t}, 0.2, "expo.out");
""" for i, (_, t) in enumerate(MEDIA)) + """
      var out6 = at("50") - 0.35;
      for (var i = 0; i < 5; i++) tl.fromTo($("n" + i), { opacity: 1, y: 0 }, { opacity: 0, y: -80, duration: 0.18, immediateRender: false }, out6 + i * 0.02);
      pre("j50", { opacity: 0, scale: 1.6 }); go("j50", { opacity: 1, scale: 1 }, out6 + 0.1, 0.18, "expo.in");
      roll("v50", 0, 50, out6 + 0.15, Math.max(0.5, at("journalistes") - out6), null); flash(at("journalistes") + 0.1);
      punch("j50", at("journalistes") + 0.1, 1.08);
      pre("mde", { opacity: 0, y: 24 }); go("mde", { opacity: 1, y: 0 }, at("monde") - 0.1, 0.22, "expo.out");
"""

# ---- 7 : appel entrant « États-Unis » stylisé, puis compteur 2 500 sur crème
PHONE = '<path d="M38 30 L56 30 L64 52 L54 60 C60 74 70 84 84 90 L92 80 L114 88 L114 106 C114 112 108 116 100 116 C62 112 32 82 28 44 C28 36 32 30 38 30 Z"/>'
S7_CSS = """
    .§call { position: absolute; left: 150px; top: 380px; width: 780px; box-sizing: border-box; padding: 44px 40px 46px; border-radius: 48px;
      background: ⟦TEXT⟧; text-align: center; box-shadow: 0 30px 90px rgba(0,0,0,0.55); border-bottom: 14px solid ⟦LINE⟧; opacity: 0; }
    .§call .§cl { font: 36px/1 ⟦FU⟧, sans-serif; letter-spacing: 0.14em; color: rgba(10,10,10,0.6); }
    .§call .§cu { margin-top: 26px; font: 104px/1 ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; }
    .§ring { position: relative; width: 190px; height: 190px; margin: 34px auto 0; }
    .§ring i { position: absolute; inset: 0; border-radius: 50%; border: 6px solid ⟦LINE⟧; opacity: 0; }
    .§ring b { position: absolute; inset: 30px; border-radius: 50%; background: ⟦LINE⟧; }
    .§ring svg { position: absolute; left: 55px; top: 55px; width: 80px; height: 80px; fill: ⟦TEXT⟧; }
"""
S7_HUD = (FL + '<div class="§call" id="§call"><div class="§cl">APPEL ENTRANT</div><div class="§cu" id="§cu">ÉTATS-UNIS</div>'
          '<div class="§ring" id="§rg"><i id="§r1"></i><i id="§r2"></i><b></b><svg viewBox="0 0 140 140">' + PHONE + '</svg></div></div>'
          + CREAM + '<div class="§dk" id="§mu" style="top:380px;font-size:66px">UN MUSÉE DE PLUS DE</div>'
          '<div class="§dk" id="§k25" style="top:500px;font-size:250px"><span id="§v25">0</span></div>'
          '<i class="§ul" id="§kul" style="left:190px;top:780px;width:700px"></i>'
          '<div class="§dk" id="§veh" style="top:830px;font-size:104px">VÉHICULES</div>'
          '<div class="§stp" id="§ach" style="top:1000px"><span style="font-size:84px">VEUT L\'ACHETER</span></div>')
S7_JS = VJS + """
      pre("call", { opacity: 0, y: 60, scale: 0.9 }); go("call", { opacity: 1, y: 0, scale: 1 }, at("appel") - 0.15, 0.25, "back.out(1.8)");
      tl.fromTo($("call"), { rotation: 0 }, { rotation: 2, duration: 0.06, yoyo: true, repeat: 9, ease: "sine.inOut", immediateRender: false }, at("appel") + 0.1);
      ["r1", "r2"].forEach(function (id, j) {
        for (var k = 0; k < 4; k++) tl.fromTo($(id), { opacity: 0.9, scale: 1 }, { opacity: 0, scale: 1.7, duration: 0.6, ease: "power1.out", immediateRender: false },
          at("appel") + j * 0.3 + k * 0.6);
      });
      pre("cu", { opacity: 0, y: 20 }); go("cu", { opacity: 1, y: 0 }, at("états-unis") - 0.1, 0.22, "expo.out"); punch("cu", at("états-unis") + 0.2, 1.1);
      var c7 = at("propriétaire") - 0.15;
      tl.fromTo($("call"), { opacity: 1 }, { opacity: 0, duration: 0.12, immediateRender: false }, c7);
      creamOn(at("musée") - 0.2);
      pre("mu", { opacity: 0, y: 24 }); go("mu", { opacity: 1, y: 0 }, at("musée") - 0.1, 0.22, "expo.out");
      tl.set($("k25"), { opacity: 1 }, at("plus") - 0.05);
      roll("v25", 0, 2500, at("plus") - 0.05, Math.max(0.6, at("véhicules") - at("plus")), function (v) { return v >= 1000 ? Math.floor(v / 1000) + " " + ("00" + (v % 1000)).slice(-3) : "" + v; });
      ulIn("kul", at("véhicules") - 0.05); flash(at("véhicules"));
      pre("veh", { opacity: 0, y: 24 }); go("veh", { opacity: 1, y: 0 }, at("véhicules") - 0.05, 0.22, "expo.out");
      pre("ach", { opacity: 0, scale: 2 }); go("ach", { opacity: 1, scale: 1 }, at("l'acheter") - 0.08, 0.16, "expo.in"); shake("ach", at("l'acheter") + 0.08);
"""

# ---- 8 : la traversée France -> Floride sur crème, puis avant / après
S8_CSS = """
    #§map { position: absolute; left: 0; top: 330px; width: 1080px; height: 820px; overflow: visible; opacity: 0; }
    #§map text { font-family: ⟦FT⟧, sans-serif; fill: #0A0A0A; }
    .§ba { position: absolute; left: 0; top: 260px; width: 1080px; text-align: center; opacity: 0; }
    .§ba span { display: inline-block; padding: 16px 36px 10px; border-radius: 14px; background: ⟦TEXT⟧; color: #0A0A0A; font: 76px/1 ⟦FT⟧, sans-serif;
      border-bottom: 12px solid ⟦LINE⟧; box-shadow: 0 20px 60px rgba(0,0,0,0.45); }
"""
S8_HUD = (FL + '<div class="§ba" id="§av"><span>AVANT</span></div><div class="§ba" id="§ap"><span>APRÈS</span></div>' + CREAM
          + '<svg id="§map" viewBox="0 0 1080 820">'
          '<text x="540" y="470" text-anchor="middle" font-size="58" style="fill:rgba(10,10,10,0.35);letter-spacing:0.2em">ATLANTIQUE</text>'
          '<path id="§rt" d="M840 360 C 720 120, 330 160, 220 560" fill="none" stroke="#8B7355" stroke-width="12" stroke-linecap="round" stroke-dasharray="1200" stroke-dashoffset="1200"/>'
          '<g id="§pf"><circle cx="840" cy="360" r="26" fill="#0A0A0A"/><text x="840" y="440" text-anchor="middle" font-size="64">FRANCE</text></g>'
          '<g id="§pu"><circle cx="220" cy="560" r="30" fill="#8B7355"/><circle id="§pr" cx="220" cy="560" r="30" fill="none" stroke="#8B7355" stroke-width="6"/>'
          '<text x="220" y="650" text-anchor="middle" font-size="64">FLORIDE</text></g>'
          '<circle id="§dot" r="16" fill="#0A0A0A"/></svg>')
S8_JS = VJS + """
      var m0 = at("l'atlantique") - 0.5, m1 = at("entièrement") - 0.08;
      creamOn(m0); tl.set($("map"), { opacity: 1 }, m0);
      tl.set($("pu"), { opacity: 0 }, 0); tl.set($("dot"), { opacity: 0 }, 0);
      tl.fromTo($("pf"), { opacity: 0, scale: 0.4, svgOrigin: "840 360" }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }, m0);
      tl.fromTo($("rt"), { strokeDashoffset: 1200 }, { strokeDashoffset: 0, duration: Math.max(0.6, m1 - m0 - 0.45), ease: "power2.inOut", immediateRender: false }, m0 + 0.15);
      var RP = { p: 0 };
      function bz(t, a, b, c, d) { var u = 1 - t; return u * u * u * a + 3 * u * u * t * b + 3 * u * t * t * c + t * t * t * d; }
      tl.set($("dot"), { opacity: 1 }, m0 + 0.15);
      tl.fromTo(RP, { p: 0 }, { p: 1, duration: Math.max(0.6, m1 - m0 - 0.45), ease: "power2.inOut", immediateRender: false,
        onUpdate: function () { $("dot").setAttribute("cx", bz(RP.p, 840, 720, 330, 220)); $("dot").setAttribute("cy", bz(RP.p, 360, 120, 160, 560)); } }, m0 + 0.15);
      tl.fromTo($("pu"), { opacity: 0, scale: 0.4, svgOrigin: "220 560" }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }, m1 - 0.3);
      tl.fromTo($("pr"), { opacity: 0.9, scale: 1, svgOrigin: "220 560" }, { opacity: 0, scale: 2.4, duration: 0.5, immediateRender: false }, m1 - 0.25);
      creamOff(m1); tl.fromTo($("map"), { opacity: 1 }, { opacity: 0, duration: 0.1, immediateRender: false }, m1);
      pre("av", { opacity: 0, scale: 1.4 }); go("av", { opacity: 1, scale: 1 }, m1, 0.14, "expo.in");
      hideAt("av", at("restaurée") - 0.1); flash(at("restaurée") - 0.1);
      pre("ap", { opacity: 0, scale: 1.4 }); go("ap", { opacity: 1, scale: 1 }, at("restaurée") - 0.1, 0.14, "expo.in"); shake("ap", at("restaurée") + 0.05);
      hideAt("ap", at("l'anniversaire") - 0.15);
"""


# ---- 10 : la phrase clé en grand, mot à mot sur la photo, puis le carton final (2 s sans voix)
def words_js(chunks, groups, tops, size):
    """groups: list of (first chunk index, last chunk index) shown together; each word appears when it is said"""
    toks = [t for ch in chunks for t in ch.split(" ") if t]
    cnt, occ, idx = {}, [], 0
    for t in toks:
        n = re.sub(r"[^\w'’-]", "", t.lower().replace("*", "").replace("~", "")); cnt[n] = cnt.get(n, 0) + 1; occ.append((n, cnt[n]))
    starts = [0]
    for ch in chunks:
        starts.append(starts[-1] + len([t for t in ch.split(" ") if t]))
    hud, js = "", ""
    for g, (a, b) in enumerate(groups):
        hud += f'<div class="§kw" id="§w{g}" style="top:{tops[g]}px;font-size:{size[g]}px">'
        for k in range(starts[a], starts[b + 1]):
            t = toks[k]; disp = t.replace("*", "").replace("~", " ").upper()
            cls = ' style="border-bottom:12px solid #8B7355;padding-bottom:2px"' if "*" in t else ""
            hud += f'<span class="§sw" id="§x{k}"{cls}>{disp}</span> '
            n, o = occ[k]
            js += f'      pre("x{k}", {{ opacity: 0, y: 30 }}); go("x{k}", {{ opacity: 1, y: 0 }}, at("{n}", {o}) - 0.06, 0.16, "expo.out");\n'
        hud += "</div>"
        if g + 1 < len(groups):
            n, o = occ[starts[groups[g + 1][0]]]
            js += f'      tl.fromTo($("w{g}"), {{ opacity: 1 }}, {{ opacity: 0, duration: 0.12, immediateRender: false }}, at("{n}", {o}) - 0.2);\n'
    return hud, js


C10 = ["Dans *l'automobile*,", "ce qui compte,", "ce n'est pas la voiture", "que tu *as*.", "C'est la *valeur*", "que tu sais donner", "à ce que tu *vends*.",
       "Et ça,", "c'est un *métier*."]
W_HUD, W_JS = words_js(C10, [(0, 3), (4, 6), (7, 8)], [300, 300, 380], [84, 100, 130])
S10_HUD = (W_HUD + FL + CREAM
           + '<img id="§logo" src="assets/img/charte-logo-dk.svg" style="position:absolute;left:330px;top:330px;width:420px;opacity:0">'
           '<div class="§dk" id="§gh" style="top:690px;font-size:92px">GUILLAUME HERBIN</div>'
           '<div class="§dk" id="§fd" style="top:800px;font-size:44px;font-family:⟦FU⟧,sans-serif;letter-spacing:0.06em">FONDATEUR DU PROGRAMME FORGE</div>'
           '<i class="§ul" id="§eul" style="left:340px;top:890px;width:400px"></i>'
           '<div class="§dk" id="§cta" style="top:950px;font-size:62px;line-height:1.12">ABONNE-TOI POUR<br>APPRENDRE LE <span class="§br">MÉTIER</span></div>')
S10_JS = VJS + W_JS + """
      flash(at("métier") - 0.02);
      var e0 = atEnd("métier") + 0.35;
      creamOn(e0, 0.22); tl.set(root.querySelectorAll(".sub-chunk"), { opacity: 0 }, e0 + 0.1);
      tl.fromTo($("w2"), { opacity: 1 }, { opacity: 0, duration: 0.15, immediateRender: false }, e0);
      pre("logo", { opacity: 0, y: -24 }); go("logo", { opacity: 1, y: 0 }, e0 + 0.1, 0.35, "expo.out");
      pre("gh", { opacity: 0, y: 24 }); go("gh", { opacity: 1, y: 0 }, e0 + 0.25, 0.3, "expo.out");
      pre("fd", { opacity: 0 }); go("fd", { opacity: 1 }, e0 + 0.4, 0.3);
      ulIn("eul", e0 + 0.5);
      pre("cta", { opacity: 0, scale: 1.2 }); go("cta", { opacity: 1, scale: 1 }, e0 + 0.65, 0.25, "expo.out");
"""

SCENES = [
 dict(id="01-hook", name="12 mètres, une guitare", window=(0, 5),
      sfx=HOOK + [("whoosh-short", "forme", 1, -.15, .3), ("impact-bass-2", "disparue", 1, -.05, .22)],
      chunks=["*12* mètres de long.", "En forme de *guitare*.", "Disparue depuis", "des *décennies*."],
      shots=[("el-capot1", None, "50% 50%"), ("el-d0300", "forme", "50% 50%"), ("el-sol-profil", "disparue", "50% 50%"), ("el-d0287", "décennies", "50% 50%")],
      items=[K("EN FORME DE GUITARE", "guitare", 330, 80, "t"), T("DISPARUE DEPUIS|DES DÉCENNIES", "disparue", 300, 92)],
      extra=(ELC + S1_CSS, S1_HUD, S1_JS)),
 dict(id="02-improbable", name="La plus improbable", window=(5, 10),
      sfx=[("whoosh-short", None, 0, 0.0, .25), ("impact-bass-1", "improbable", 1, -.05, .2)],
      chunks=["De toutes les voitures", "que j'ai vendues", "depuis *2010*,", "c'est la plus *improbable*."],
      shots=[("el-debout", None, "50% 50%"), ("el-appuye", "depuis", "50% 50%"), ("el-d0291", "improbable", "50% 50%")],
      items=[K("VENDEUR DEPUIS 2010", "2010", 330, 70, "t"), T("LA PLUS|IMPROBABLE", "improbable", 300, 110)],
      extra=(ELC, FL, VJS + '      flash(at("improbable") - 0.05);\n')),
 dict(id="03-origine", name="Cadillac 1970, Jay Ohrberg", window=(10, 17),
      sfx=[("whoosh-short", "transformée", 1, -.15, .25), ("pop", "jayohrberg", 1, -.05, .3), ("impact-bass-2", "elvispresley", 1, -.05, .22)],
      chunks=["À l'origine,", "une *Cadillac*", "de *1970*,", "transformée", "par *Jay~Ohrberg*", "en hommage", "à *Elvis~Presley*."],
      shots=[("el-vid", None, 7.0), ("el-d0289", "1970", "50% 50%"), ("el-vid", "transformée", 11.0), ("el-vid", "jayohrberg", 14.6),
             ("el-vid", "hommage", 19.0), ("el-sol-ailerons", "elvispresley", "50% 50%")],
      items=[SRC("CADILLAC ELDORADO 1970", "cadillac", 1140), T("TRANSFORMÉE PAR|JAY OHRBERG", "jayohrberg", 300, 96),
             T("EN HOMMAGE À|ELVIS PRESLEY", "hommage", 300, 100)],
      extra=(ELC, FL, VJS + '      flash(at("elvispresley") - 0.05);\n')),
 dict(id="04-retrouve", name="Devine où", window=(17, 22),
      sfx=[("pop", "retrouve", 1, -.05, .3), ("impact-bass-1", "france", 1, -.08, .24)],
      chunks=["Et *devine*", "où je la retrouve~?", "En *France*,", "chez un *collectionneur*."],
      shots=[("el-hangar", None, "50% 50%")],
      items=[T("EN FRANCE", "france", 300, 110), K("CHEZ UN COLLECTIONNEUR", "collectionneur", 440, 64)],
      extra=(ELC, S4_HUD, S4_JS)),
 dict(id="05-epave", name="L'épave", window=(22, 28),
      sfx=[("glitch-2", "lambeaux", 1, 0, .1), ("impact-bass-2", "l'acheter", 1, -.05, .26)],
      chunks=["Elle ne *roule* plus,", "la peinture tombe", "en *lambeaux*…", "mais je décide", "de *l'acheter*."],
      shots=[("el-vid", None, 4.2), ("el-vid", "peinture", 9.2), ("el-d0308", "lambeaux", "50% 50%"), ("el-camion1", "décide", "50% 50%")],
      items=[T("ELLE NE ROULE PLUS", "roule", 300, 92), T("PEINTURE|EN LAMBEAUX", "lambeaux", 300, 100), ST("ACHETÉE", "l'acheter", 990, "x")],
      extra=(ELC, FL, VJS + '      hideAt("i1", at("décide") - 0.12);\n')),
 dict(id="06-medias", name="Tout s'emballe", window=(28, 34),
      sfx=[("whoosh-short", "s'emballe", 1, -.15, .3), ("click", "radio", 1, -.08, .4), ("click", "télé", 1, -.08, .4), ("click", "presse", 1, -.08, .4),
           ("click", "presse", 1, .24, .35), ("click", "presse", 1, .44, .35), ("impact-bass-1", "journalistes", 1, 0, .24)],
      chunks=["Et là,", "tout *s'emballe*.", "*Radio*,", "*télé*,", "*presse*…", "Plus de *50* journalistes", "du monde entier", "me *contactent*."],
      shots=[("el-sol-34", None, "50% 50%"), ("el-d0290", "radio", "50% 50%"), ("el-sol-arriere", "télé", "50% 50%"), ("el-d0293", "presse", "50% 50%"),
             ("el-d0295", "50", "50% 50%"), ("el-vid", "contactent", 24.0)],
      items=[T("TOUT S'EMBALLE", "s'emballe", 300, 100)],
      extra=(ELC, S6_HUD, S6_JS + '      hideAt("i0", at("radio") - 0.15);\n')),
 dict(id="07-appel", name="L'appel des États-Unis", window=(34, 41),
      sfx=[("notification", "appel", 1, -.1, .35), ("notification", "états-unis", 1, 0, .25), ("whoosh-short", "musée", 1, -.2, .25),
           ("sparkle", "véhicules", 1, 0, .25), ("impact-bass-2", "l'acheter", 1, -.05, .24)],
      chunks=["Jusqu'au jour", "où je reçois", "un *appel*", "des *États-Unis*.", "Le propriétaire", "d'un *musée*", "de plus de *2~500* véhicules", "veut me *l'acheter*."],
      shots=[("el-d0292", None, "50% 50%"), ("el-vid", "appel", 0.4)],
      items=[],
      extra=(ELC + S7_CSS, S7_HUD, S7_JS)),
 dict(id="08-traversee", name="La traversée", window=(41, 48),
      sfx=[("impact-bass-1", "vente", 1, -.05, .2), ("whoosh-cinematic", "l'atlantique", 1, -.5, .22), ("pop", "entièrement", 1, -.1, .3),
           ("sparkle", "restaurée", 1, -.1, .3)],
      chunks=["On conclut la *vente*.", "Elle traverse *l'Atlantique*,", "elle est entièrement", "*restaurée*", "et dévoilée", "le jour de *l'anniversaire*", "d'Elvis."],
      shots=[("el-camion2", None, "50% 50%"), ("el-d0306", "entièrement", "50% 50%"), ("el-apres", "restaurée", "50% 50%")],
      items=[T("VENDUE", "vente", 300, 120), K("DÉVOILÉE LE JOUR|DE L'ANNIVERSAIRE D'ELVIS".replace("|", "<br>"), "l'anniversaire", 280, 62)],
      extra=(ELC + S8_CSS, S8_HUD, S8_JS + '      hideAt("i0", at("l\'atlantique") - 0.5);\n')),
 dict(id="09-floride", name="Exposée en Floride", window=(48, 51),
      sfx=[("whoosh-short", None, 0, 0.0, .25), ("impact-bass-2", "floride", 1, -.05, .22)],
      chunks=["Aujourd'hui,", "elle est exposée", "en *Floride*."],
      shots=[("el-musee", None, "50% 50%")],
      items=[T("EXPOSÉE|EN FLORIDE", "exposée", 300, 104), SRC("ORLANDO AUTO MUSEUM", "floride", 560)],
      extra=(ELC + "    .§gsrc { font-size: 46px !important; }\n", FL, VJS + '      flash(at("floride") - 0.05);\n')),
 dict(id="10-valeur", name="La valeur", window=(51, 62),
      sfx=[("whoosh-cinematic", None, 0, 0.0, .2), ("impact-bass-1", "valeur", 1, -.05, .22), ("impact-bass-2", "métier", 1, -.05, .28),
           ("whoosh-short", "métier", 1, .7, .25)],
      chunks=C10,
      shots=[("el-flou", None, "50% 50%"), ("el-flou-serre", "valeur", "50% 50%")],
      items=[],
      extra=(ELC, S10_HUD, S10_JS)),
]
