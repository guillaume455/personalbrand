# Reel « la Lotus Elise orange » (FORGE), une de mes premières ventes, en dépôt-vente, en 2010.
# Matière : une seule photo de la Lotus (2009) et son détourage, découpés par forge/make_lotus.py en plans différents
# (banque/forge/lo-*.jpg) pour qu'aucun cadre ne revienne deux fois ; trois photos de Guillaume (2010 et aujourd'hui).
# L'histoire se comprend sans le son : schéma crème « l'Hexagone » (vendeur, moi, acheteur, garage), chèque dessiné,
# mots clés en grand. L'orange ne vient que de la voiture ; tout l'habillage reste crème et bronze.
# Logo seulement sur le carton final (2 s sans voix). Aucun nom de vendeur ni d'acheteur, aucune mention de BH.
import os, re, math
exec(open("forge/specs/elvis.py").read())
IMAGES = ["banque/forge/lo-mini.png"]
SPOKEN_SYL = {"5000": 3, "2010": 3, "21": 3, "3000": 2, "lotuselise": 4}

# ---- le schéma : un hexagone (la France), des points, des flèches vers « MOI »
HX, HY, HR = 460, 470, 330
HEX = " ".join(f"{HX + HR * math.cos(math.radians(a)):.0f},{HY + HR * math.sin(math.radians(a)):.0f}" for a in range(0, 360, 60))
POS = dict(moi=(460, 470), v0=(620, 330), v1=(930, 140), c0=(620, 215), c1=(330, 360), ach=(290, 660), gar=(650, 650))
WRENCH = ('<path d="M-14 22 L10 -2 A18 18 0 0 0 30 -26 L20 -16 L10 -18 L8 -28 L18 -38 A18 18 0 0 0 -6 -18 L-30 6 A11 11 0 0 0 -14 22 Z" '
          'fill="#F8F6F3"/>')


def node(nid, label, sub="", r=30, fill="#8B7355", inner=""):
    s = f'<text y="{r + 52}" text-anchor="middle" font-size="44">{label}</text>'
    if sub:
        s += f'<text id="§{nid}s" y="{r + 92}" text-anchor="middle" font-size="30" style="fill:rgba(10,10,10,0.6);letter-spacing:0.06em">{sub}</text>'
    return f'<g id="§{nid}"><circle r="{r}" fill="{fill}"/>{inner}{s}</g>'


def arrow(aid, a, b):
    (x1, y1), (x2, y2) = POS[a], POS[b]
    d = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / d, (y2 - y1) / d
    x1, y1, x2, y2 = x1 + ux * 50, y1 + uy * 50, x2 - ux * 62, y2 - uy * 62
    L = math.hypot(x2 - x1, y2 - y1)
    return (f'<line id="§{aid}" x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#8B7355" stroke-width="10" stroke-linecap="round" '
            f'stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}" opacity="0"/>'), L


AV, LV = arrow("av", "v1", "moi"); AA, LA = arrow("aa", "ach", "moi"); AG, LG = arrow("ag", "gar", "moi")
SCHEMA = ('<svg id="§sch" viewBox="0 0 1080 900" style="position:absolute;left:0;top:300px;width:1080px;height:900px;overflow:visible;opacity:0">'
          f'<polygon id="§hx" points="{HEX}" fill="rgba(139,115,85,0.10)" stroke="#8B7355" stroke-width="6" stroke-dasharray="18 14"/>'
          f'<text x="{HX}" y="{HY - HR + 90}" text-anchor="middle" font-size="34" style="fill:rgba(10,10,10,0.55);letter-spacing:0.3em">FRANCE</text>'
          + AV + AA + AG
          + '<image id="§car" href="assets/img/lo-mini.png" x="-120" y="-79" width="240" height="157"/>'
          + node("nv", "VENDEUR", "À L'ÉTRANGER") + node("na", "ACHETEUR", "ACOMPTE VERSÉ")
          + node("ng", "GARAGE", "", 44, "#0A0A0A", WRENCH + '<text id="§gq" x="46" y="-34" font-size="90" style="fill:#8B7355">?</text>')
          + '<circle id="§mr" cx="460" cy="470" r="44" fill="none" stroke="#8B7355" stroke-width="8" opacity="0"/>'
          + node("nm", "MOI", "", 44, "#0A0A0A") + '</svg>')
SCH_CSS = """
    #§sch text { font-family: ⟦FT⟧, sans-serif; fill: #0A0A0A; }
"""


def place(**kw):
    """initial positions of the schema elements in this scene: place(nm="moi", nv="v1", car=None…), None = hidden"""
    js = ""
    for el, p in kw.items():
        if p is None:
            js += f'      pre("{el}", {{ opacity: 0 }});\n'
        else:
            x, y = POS[p]
            js += f'      pre("{el}", {{ x: {x}, y: {y}, opacity: 1, transformOrigin: "50% 30%" }});\n'
    return js


def move(el, p, t, d=0.45):
    x, y = POS[p]
    return f'      tl.to($("{el}"), {{ x: {x}, y: {y}, duration: {d}, ease: "power3.inOut" }}, {t});\n'


def pop(el, p, t):
    x, y = POS[p]
    return (f'      pre("{el}", {{ x: {x}, y: {y}, opacity: 0, scale: 0.3, transformOrigin: "50% 30%" }});\n'
            f'      go("{el}", {{ opacity: 1, scale: 1 }}, {t}, 0.3, "back.out(2.2)");\n')


def draw(aid, L, t, d=0.35):
    return f'      tl.fromTo($("{aid}"), {{ strokeDashoffset: {L:.0f}, opacity: 1 }}, {{ strokeDashoffset: 0, opacity: 1, duration: {d}, ease: "power2.out", immediateRender: false }}, {t});\n'


def full(aid, L):
    return f'      tl.set($("{aid}"), {{ strokeDashoffset: 0, opacity: 1 }}, 0);\n'


LO = ELC + SCH_CSS + """
    .§wd { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }
    .§wd span { position: relative; display: inline-block; padding: 18px 40px 12px; border-radius: 16px; background: #0A0A0A; color: #F8F6F3;
      font: 84px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.3); }
    .§wd em { position: absolute; left: 24px; right: 24px; top: 50%; height: 12px; margin-top: -6px; border-radius: 6px; background: ⟦LINE⟧;
      transform: scaleX(0); transform-origin: 0 50%; }
    .§chq { position: absolute; left: 70px; top: 520px; width: 940px; height: 470px; box-sizing: border-box; padding: 40px 50px; border-radius: 22px;
      background: linear-gradient(135deg, #FFFFFF 0%, #F8F6F3 60%, #EFE7DA 100%); border: 4px solid ⟦LINE⟧; box-shadow: 0 40px 100px rgba(0,0,0,0.35);
      opacity: 0; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; }
    .§chq .§cq1 { font: 34px/1 ⟦FU⟧, sans-serif; letter-spacing: 0.3em; color: ⟦LINE⟧; }
    .§chq .§cq2 { position: absolute; right: 50px; top: 110px; padding: 20px 34px 12px; border: 5px solid #0A0A0A; border-radius: 12px; font-size: 120px; line-height: 1; }
    .§chq .§cq3 { position: absolute; left: 50px; top: 150px; font-size: 64px; }
    .§chq i { position: absolute; left: 50px; right: 50px; height: 3px; background: rgba(10,10,10,0.25); }
    .§chq svg { position: absolute; right: 70px; bottom: 40px; width: 330px; height: 110px; overflow: visible; }
"""

# ---- 1 : la vraie photo, zoom lent vers le visage dès la première image ; 5 000 € puis « PAS À MOI »
S1_CSS = "    #§g0 { transform-origin: 50% 39%; }\n"
S1_HUD = FL + ('<div class="§etq" id="§m5" style="top:330px"><span>5 000 €</span></div>'
               '<div class="§stp" id="§pam" style="top:330px"><span>PAS À MOI</span></div>')
S1_JS = VJS + """
      pre("m5", { opacity: 0, scale: 1.5 }); go("m5", { opacity: 1, scale: 1 }, at("5000") - 0.08, 0.16, "expo.in"); punch("m5", at("euros") + 0.05, 1.08);
      hideAt("m5", at("m'appartient") - 0.12);
      pre("pam", { opacity: 0, scale: 2 }); go("pam", { opacity: 1, scale: 1 }, at("pas") - 0.06, 0.16, "expo.in"); shake("pam", at("pas") + 0.1);
      flash(at("pas") + 0.08);
"""

# ---- 2 : 2010, 21 ans, 3 000 € sur la photo
S2_HUD = FL + ('<div class="§etq" id="§y" style="top:380px"><span style="font-size:150px">2010</span></div>'
               '<div class="§etq" id="§ag" style="top:620px"><span>21 ANS</span></div>'
               '<div class="§etq" id="§eu" style="top:810px"><span>3 000 €<small>EN POCHE</small></span></div>')
S2_JS = VJS + """
      pre("y", { opacity: 0, scale: 1.6, rotation: -6 }); go("y", { opacity: 1, scale: 1, rotation: -3 }, at("2010") - 0.08, 0.18, "expo.in"); flash(at("2010") + 0.05);
      pre("ag", { opacity: 0, x: -160 }); go("ag", { opacity: 1, x: 0 }, at("21") - 0.08, 0.22, "expo.out");
      pre("eu", { opacity: 0, x: 160 }); go("eu", { opacity: 1, x: 0 }, at("3000") - 0.08, 0.22, "expo.out"); punch("eu", at("poche"), 1.08);
"""

# ---- 3 : la Lotus détourée, puis le schéma : le vendeur part hors de France, la voiture reste et vient vers moi ;
#          l'acheteur arrive, son chèque d'acompte (dessiné) glisse, « SANS L'AVOIR VUE »
SIGN = '<path id="§sg" d="M10 80 C 40 10, 60 10, 70 60 S 110 100, 130 40 S 170 0, 190 60 S 240 90, 270 30 L 320 50" fill="none" stroke="#0A0A0A" stroke-width="6" stroke-linecap="round" stroke-dasharray="620" stroke-dashoffset="620"/>'
CHQ = ('<div class="§chq" id="§chq"><div class="§cq1">CHÈQUE D\'ACOMPTE</div><div class="§cq3">ACOMPTE</div><div class="§cq2">5 000 €</div>'
       '<i style="top:290px"></i><i style="top:350px;right:420px"></i><svg viewBox="0 0 330 110">' + SIGN + '</svg></div>')
S3_HUD = (FL + CREAM + '<div class="§dk" id="§le" style="top:330px;font-size:120px">LOTUS ELISE</div><i class="§ul" id="§leu" style="left:300px;top:470px;width:480px"></i>'
          + SCHEMA + CHQ + '<div class="§stp" id="§vue" style="top:1010px"><span style="font-size:76px">SANS L\'AVOIR VUE</span></div>')
S3_JS = (VJS + """
      tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, 0);
      pre("le", { opacity: 0, y: 40 }); go("le", { opacity: 1, y: 0 }, 0.05, 0.35, "expo.out"); ulIn("leu", 0.3);
      var s0 = at("part") - 0.15;
      ["le", "leu"].forEach(function (id) { tl.to($(id), { opacity: 0, duration: 0.12 }, s0); });
      creamOn(s0, 0.15); tl.set($("sch"), { opacity: 1 }, s0);
      tl.fromTo($("hx"), { opacity: 0, scale: 0.85, svgOrigin: "460 470" }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }, s0);
""" + place(nm=None, nv=None, na=None, ng=None, car=None, mr=None) + pop("nv", "v0", "s0 + 0.05") + pop("car", "c0", "s0 + 0.1") + pop("nm", "moi", "s0 + 0.15")
    + move("nv", "v1", 'at("l\'étranger") - 0.2', 0.6) + """      flash(at("l'étranger") + 0.3);
""" + move("car", "c1", 'at("confie") - 0.1', 0.5) + """      punch("nm", at("voiture") - 0.05, 1.2);
""" + pop("na", "ach", 'at("acheteur") - 0.1') + """
      pre("chq", { opacity: 0, x: -500, y: 260, rotation: -14, scale: 0.4 });
      go("chq", { opacity: 1, x: 0, y: 0, rotation: -4, scale: 1 }, at("réserve") - 0.12, 0.35, "expo.out");
      tl.fromTo($("sg"), { strokeDashoffset: 620 }, { strokeDashoffset: 0, duration: 0.5, ease: "power1.inOut", immediateRender: false }, at("réserve") + 0.25);
      pre("vue", { opacity: 0, scale: 2 }); go("vue", { opacity: 1, scale: 1 }, at("vue") - 0.1, 0.16, "expo.in"); shake("vue", at("vue") + 0.06);
""")

# ---- 5 : le garage entre dans le schéma, avec un « ? » qui pulse ; le rythme se tend
S5_HUD = FL + CREAM + SCHEMA
S5_JS = (VJS + """
      creamOn(0, 0); tl.set($("sch"), { opacity: 1 }, 0);
""" + place(nm="moi", nv="v1", na="ach", car="c1", ng=None, mr=None) + pop("ng", "gar", 'at("mécanique") - 0.1') + """
      tl.fromTo($("gq"), { scale: 1 }, { scale: 1.35, duration: 0.18, yoyo: true, repeat: 7, ease: "sine.inOut", transformOrigin: "50% 50%", immediateRender: false }, at("mécanique") + 0.25);
      flash(at("mécanique") + 0.05);
      tl.fromTo($("sch"), { x: 0 }, { x: 14, duration: 0.05, yoyo: true, repeat: 7, ease: "none", immediateRender: false }, at("rien") - 0.05);
      punch("nm", at("rien"), 1.3); flash(at("rien"));
""")

# ---- 6 : la question, mot à mot, en grand
C6 = ["Comment savoir", "si le *travail*", "est bien *fait*~?"]
Q_HUD, Q_JS = words_js(C6, [(0, 2)], [620], [118])
S6_HUD = Q_HUD + FL
S6_JS = VJS + Q_JS + '      flash(at("fait") + 0.05);\n'

# ---- 7 : le schéma complet, tout converge vers « MOI »
S7_HUD = FL + CREAM + SCHEMA + '<div class="§stp" id="§par" style="top:1100px"><span style="font-size:80px">TENIR PAROLE</span></div>'
S7_JS = (VJS + """
      creamOn(0, 0); tl.set($("sch"), { opacity: 1 }, 0);
""" + place(nm="moi", nv="v1", na="ach", car="c1", ng="gar", mr=None) + """
      tl.set($("gq"), { opacity: 0 }, 0);
      punch("nv", at("vendeur") - 0.05, 1.3);
""" + draw("av", LV, 'at("vendeur")') + """      punch("na", at("l'acheteur") - 0.05, 1.3);
""" + draw("aa", LA, 'at("l\'acheteur")') + draw("ag", LG, 'at("moi") - 0.1', 0.25) + """
      tl.fromTo($("nm"), { scale: 1 }, { scale: 1.5, duration: 0.25, ease: "back.out(2)", immediateRender: false }, at("moi"));
      for (var k = 0; k < 3; k++) tl.fromTo($("mr"), { opacity: 0.9, scale: 1, svgOrigin: "460 470" }, { opacity: 0, scale: 2.4, duration: 0.6, ease: "power1.out", immediateRender: false }, at("moi") + 0.1 + k * 0.4);
      pre("par", { opacity: 0, scale: 2 }); go("par", { opacity: 1, scale: 1 }, at("parole") - 0.08, 0.16, "expo.in"); shake("par", at("parole") + 0.08);
      flash(at("parole") + 0.08);
""")

# ---- 8 : Guillaume en 2010, les trois verbes un par un, en grand
VERBS = [("JE ME DÉBROUILLE", "débrouille"), ("JE POSE DES QUESTIONS", "questions"), ("JE TROUVE DES SOLUTIONS", "solutions")]
S8_HUD = FL + "".join(f'<div class="§etq" id="§vb{i}" style="top:{760 + i * 150}px"><span style="font-size:66px">{t}</span></div>' for i, (t, _) in enumerate(VERBS))
S8_JS = VJS + "".join(f"""      pre("vb{i}", {{ opacity: 0, x: {-220 if i % 2 == 0 else 220}, rotation: {-3 if i % 2 == 0 else 3} }});
      go("vb{i}", {{ opacity: 1, x: 0, rotation: {-1.5 if i % 2 == 0 else 1.5} }}, at("{c}") - 0.25, 0.22, "expo.out");
""" for i, (_, c) in enumerate(VERBS)) + '      flash(at("solutions") - 0.05);\n'

# ---- 9 : retour sur la Lotus. VENDUE, puis SANS JAMAIS L'ACHETER
S9_HUD = FL + ('<div class="§stp" id="§vd" style="top:780px"><span>VENDUE</span></div>'
               '<div class="§etq" id="§sj" style="top:760px"><span style="font-size:92px;line-height:1.05">SANS JAMAIS<br>L\'ACHETER</span></div>')
S9_JS = VJS + """
      pre("vd", { opacity: 0, scale: 2 }); go("vd", { opacity: 1, scale: 1 }, at("vends") - 0.08, 0.16, "expo.in"); shake("vd", at("vends") + 0.08);
      hideAt("vd", at("jamais") - 0.15);
      pre("sj", { opacity: 0, scale: 1.5 }); go("sj", { opacity: 1, scale: 1 }, at("jamais") - 0.1, 0.16, "expo.in"); punch("sj", at("l'acheter"), 1.1);
      flash(at("jamais") - 0.1);
"""

# ---- 10 : l'argent, l'expérience, les compétences s'affichent, sont barrés puis s'effacent ; « encore en train d'attendre »
WAIT = [("L'ARGENT", "l'argent"), ("L'EXPÉRIENCE", "l'expérience"), ("LES COMPÉTENCES", "compétences")]
S10_HUD = (FL + CREAM + '<div class="§dk" id="§si" style="top:340px;font-size:64px">SI J\'AVAIS ATTENDU…</div>'
           + "".join(f'<div class="§wd" id="§wt{i}" style="top:{540 + i * 170}px"><span>{t}<em id="§ws{i}"></em></span></div>' for i, (t, _) in enumerate(WAIT)))
S10_JS = VJS + """
      creamOn(0, 0);
      pre("si", { opacity: 0, y: 30 }); go("si", { opacity: 1, y: 0 }, at("attendu") - 0.2, 0.25, "expo.out");
""" + "".join(f"""      popIn("wt{i}", at("{c}") - 0.1, 0.6);
      tl.fromTo($("ws{i}"), {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.2, ease: "power3.out", immediateRender: false }}, at("lancer") - 0.35 + {i * 0.1});
      tl.to($("wt{i}"), {{ opacity: 0, y: -40, duration: 0.2 }}, at("serais") - 0.25 + {i * 0.05});
""" for i, (_, c) in enumerate(WAIT)) + """
      tl.to($("si"), { opacity: 0, duration: 0.15 }, at("serais") - 0.2);
      creamOff(at("serais") - 0.1); flash(at("serais") - 0.1);
"""

# ---- 11 : Guillaume aujourd'hui, la phrase mot à mot, puis le carton final (2 s sans voix)
C11 = ["J'ai tout *appris*", "en *commençant*.", "Seul,", "ça m'a pris", "des *années*.", "Aujourd'hui,", "je le *transmets*."]
W11_HUD, W11_JS = words_js(C11, [(0, 1), (2, 4), (5, 6)], [800, 820, 820], [104, 104, 112])
S11_HUD = (W11_HUD + FL + CREAM
           + '<img id="§logo" src="assets/img/charte-logo-dk.svg" style="position:absolute;left:330px;top:330px;width:420px;opacity:0">'
           '<div class="§dk" id="§gh" style="top:690px;font-size:92px">GUILLAUME HERBIN</div>'
           '<div class="§dk" id="§fd" style="top:800px;font-size:44px;font-family:⟦FU⟧,sans-serif;letter-spacing:0.06em">FONDATEUR DU PROGRAMME FORGE</div>'
           '<i class="§ul" id="§eul" style="left:340px;top:890px;width:400px"></i>'
           '<div class="§dk" id="§cta" style="top:950px;font-size:62px;line-height:1.12">ABONNE-TOI POUR<br>APPRENDRE LE <span class="§br">MÉTIER</span></div>')
S11_JS = VJS + W11_JS + """
      flash(at("commençant") - 0.02); flash(at("transmets") - 0.02);
      var e0 = atEnd("transmets") + 0.35;
      creamOn(e0, 0.22); tl.set(root.querySelectorAll(".sub-chunk"), { opacity: 0 }, e0 + 0.1);
      tl.fromTo($("w2"), { opacity: 1 }, { opacity: 0, duration: 0.15, immediateRender: false }, e0);
      pre("logo", { opacity: 0, y: -24 }); go("logo", { opacity: 1, y: 0 }, e0 + 0.1, 0.35, "expo.out");
      pre("gh", { opacity: 0, y: 24 }); go("gh", { opacity: 1, y: 0 }, e0 + 0.25, 0.3, "expo.out");
      pre("fd", { opacity: 0 }); go("fd", { opacity: 1 }, e0 + 0.4, 0.3);
      ulIn("eul", e0 + 0.5);
      pre("cta", { opacity: 0, scale: 1.2 }); go("cta", { opacity: 1, scale: 1 }, e0 + 0.65, 0.25, "expo.out");
"""

SCENES = [
 dict(id="01-hook", name="Un chèque pour une voiture qui n'est pas à moi", window=(0, 4.5),
      sfx=HOOK + [("impact-bass-2", "5000", 1, -.08, .24), ("glitch-2", "pas", 1, -.05, .1), ("impact-bass-1", "pas", 1, .05, .2)],
      chunks=["Un *inconnu* m'envoie", "un chèque de *5~000* euros", "pour une *Lotus~Elise*", "qui ne m'appartient", "même *pas*."],
      shots=[("lo-large", None, "50% 50%"), ("lo-visage", "m'appartient", "50% 50%")],
      items=[], extra=(LO + S1_CSS, S1_HUD, S1_JS)),
 dict(id="02-2010", name="2010, 21 ans, 3 000 €", window=(4.5, 8),
      sfx=[("whoosh-short", None, 0, 0.0, .25), ("impact-bass-1", "2010", 1, -.05, .22), ("pop", "21", 1, -.05, .3), ("pop", "3000", 1, -.05, .3)],
      chunks=["*2010*.", "J'ai *21* ans", "et *3~000* euros", "en poche."],
      shots=[("lo-pluie", None, "50% 50%"), ("lo-aile", "3000", "50% 50%")],
      items=[], extra=(LO, S2_HUD, S2_JS)),
 dict(id="03-confie", name="Il me confie sa voiture, un acheteur la réserve", window=(8, 15),
      sfx=[("whoosh-short", None, 0, 0.0, .25), ("whoosh-cinematic", "part", 1, -.2, .2), ("pop", "confie", 1, -.05, .3), ("pop", "acheteur", 1, -.05, .3),
           ("whoosh-short", "réserve", 1, -.15, .28), ("impact-bass-2", "vue", 1, -.08, .24)],
      chunks=["Le propriétaire", "de cette *Lotus*", "part vivre à *l'étranger*.", "Il me *confie*", "sa voiture.", "Je trouve un *acheteur*",
              "qui la *réserve*", "sans même l'avoir *vue*."],
      shots=[("lo-cut", None, "50% 50%")],
      items=[], extra=(LO + '    .§veil { opacity: 0 !important; }\n', S3_HUD, S3_JS)),
 dict(id="04-dur", name="Le plus dur est fait ?", window=(15, 17.5),
      sfx=[("whoosh-short", None, 0, 0.0, .25), ("impact-bass-1", "dur", 1, -.05, .2)],
      chunks=["À ce moment-là,", "je pense avoir fait", "le plus *dur*."],
      shots=[("lo-roue", None, "50% 50%")],
      items=[K("À CE MOMENT-LÀ…", None, 330, 64, "t"), T("LE PLUS DUR|EST FAIT ?", "pense", 300, 110)],
      extra=(LO, FL, VJS + '      flash(at("dur") - 0.05);\n')),
 dict(id="05-garage", name="La mécanique", window=(17.5, 22.5),
      sfx=[("glitch-2", "sauf", 1, -.05, .1), ("click", "mécanique", 1, -.05, .4), ("pop", "livraison", 1, -.05, .25), ("impact-bass-2", "rien", 1, -.05, .26)],
      chunks=["*Sauf* que la voiture", "doit passer", "par la *mécanique*", "avant la livraison.", "Et moi, à l'époque,", "je n'y connais", "absolument *rien*."],
      shots=[], items=[], extra=(LO, S5_HUD, S5_JS)),
 dict(id="06-question", name="Comment savoir ?", window=(22.5, 24.5),
      sfx=[("whoosh-short", None, 0, 0.0, .25), ("impact-bass-1", "fait", 1, -.05, .2)],
      chunks=C6, shots=[], items=[], extra=(LO, S6_HUD, S6_JS)),
 dict(id="07-converge", name="Tout repose sur moi", window=(24.5, 29),
      sfx=[("click", "vendeur", 1, -.05, .4), ("click", "l'acheteur", 1, -.05, .4), ("whoosh-short", "moi", 1, -.15, .25), ("impact-bass-2", "parole", 1, -.05, .26)],
      chunks=["Le *vendeur*", "est à l'étranger.", "*L'acheteur*", "a versé son acompte.", "Et *moi*,", "je dois tenir *parole*."],
      shots=[], items=[], extra=(LO, S7_HUD, S7_JS)),
 dict(id="08-debrouille", name="Je me débrouille", window=(29, 32.5),
      sfx=[("whoosh-short", None, 0, 0.0, .25), ("pop", "débrouille", 1, -.25, .3), ("pop", "questions", 1, -.25, .3), ("sparkle", "solutions", 1, -.25, .25)],
      chunks=["Alors je me *débrouille*.", "Je pose des *questions*.", "Je trouve des *solutions*."],
      shots=[("lo-bureau", None, "50% 50%")],
      items=[SRC("MOI, EN 2010", None, 1180)], extra=(LO, S8_HUD, S8_JS)),
 dict(id="09-vendue", name="Vendue sans l'acheter", window=(32.5, 36),
      sfx=[("whoosh-short", None, 0, 0.0, .25), ("impact-bass-2", "vends", 1, -.05, .24), ("sparkle", "jamais", 1, -.1, .25)],
      chunks=["Et finalement,", "je *vends* cette Lotus", "sans *jamais*", "avoir eu à *l'acheter*."],
      shots=[("lo-retro", None, "50% 50%")],
      items=[], extra=(LO, S9_HUD, S9_JS)),
 dict(id="10-attendre", name="Si j'avais attendu", window=(36, 42),
      sfx=[("pop", "l'argent", 1, -.1, .28), ("pop", "l'expérience", 1, -.1, .28), ("pop", "compétences", 1, -.1, .28), ("glitch-2", "lancer", 1, -.3, .1),
           ("whoosh-short", "serais", 1, -.15, .25)],
      chunks=["Si j'avais *attendu*", "d'avoir *l'argent*,", "*l'expérience*", "et les *compétences*", "pour me lancer,", "je serais peut-être", "encore en train", "*d'attendre*."],
      shots=[("lo-couloir", "serais", "50% 50%")],
      items=[K("JE SERAIS ENCORE|EN TRAIN D'ATTENDRE".replace("|", "<br>"), "serais", 330, 72, "t")],
      extra=(LO, S10_HUD, S10_JS)),
 dict(id="11-transmets", name="Aujourd'hui, je le transmets", window=(42, 50),
      sfx=[("whoosh-cinematic", None, 0, 0.0, .2), ("impact-bass-1", "commençant", 1, -.05, .22), ("impact-bass-2", "transmets", 1, -.05, .28),
           ("whoosh-short", "transmets", 1, .7, .25)],
      chunks=C11, shots=[("lo-casquette", None, "50% 50%")],
      items=[], extra=(LO, S11_HUD, S11_JS)),
]
