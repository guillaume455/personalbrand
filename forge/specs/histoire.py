# Reel « mon histoire » (FORGE) : comment Guillaume Herbin a commencé en 2010 en vendant les voitures des autres.
# De l'humain dès la première image : vraies photos de Guillaume (archives 2010 en tirages papier vieillis, photos
# d'aujourd'hui en pleine largeur) et photos de groupe des personnes formées. Préparées par forge/make_hist.py en
# banque/forge/h-*.jpg (plaques et logos floutés), jamais versionnées. Logo FORGE seulement sur le carton final.
import os
exec(open("forge/specs/questions.py").read())
IMAGES = []
SPOKEN_SYL = {"2010": 3, "21": 3, "bts": 3, "3000": 3, "100": 1, "10000": 2, "forge": 1}
Q = Q + """
    .§bg img, .§vid { filter: saturate(1.0) brightness(1.0) contrast(1.03) !important; }
"""

# ---- 2010 : tampon de l'année, puis trois étiquettes 21 ANS / BTS / 3 000 €
H_CSS = """
    #§yr { position: absolute; left: 0; top: 214px; width: 1080px; text-align: center; opacity: 0; }
    #§yr span { display: inline-block; padding: 6px 40px 2px; border: 8px solid ⟦LINE⟧; border-radius: 14px; background: rgba(10,10,10,0.86);
      font: 150px/1.02 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; transform: rotate(-4deg); box-shadow: 0 20px 60px rgba(0,0,0,0.5); }
    .§chip { position: absolute; top: 440px; width: 300px; box-sizing: border-box; padding: 18px 10px; text-align: center; border-radius: 20px;
      background: ⟦TEXT⟧; color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 16px 50px rgba(0,0,0,0.55); opacity: 0; }
    .§chip.§hot { background: #0A0A0A; color: ⟦TEXT⟧; border: 6px solid ⟦LINE⟧; }
    .§num { position: absolute; left: 0; width: 1080px; text-align: center; font: 96px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0;
      text-shadow: 0 6px 30px rgba(0,0,0,0.75); }
    .§num small { font-size: 0.62em; color: ⟦LINE⟧; }
    #§dim { position: absolute; inset: 0; background: #0A0A0A; opacity: 0; }
    #§logo { position: absolute; left: 290px; top: 420px; width: 500px; opacity: 0; }
    #§vsa { position: absolute; left: 0; top: 640px; width: 1080px; text-align: center; font: 84px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }
    #§rl { position: absolute; left: 340px; top: 850px; width: 400px; height: 6px; background: ⟦LINE⟧; transform: scaleX(0); }
    #§abo { position: absolute; left: 0; top: 900px; width: 1080px; text-align: center; font: 130px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0; }
    #§arr { position: absolute; left: 490px; top: 1060px; width: 100px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 10;
      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }
"""
CSS = C + Q + H_CSS

S2_HUD = (FL + '<div id="§yr"><span>2010</span></div>'
          + '<div class="§chip" id="§c0" style="left:60px">21 ANS</div><div class="§chip" id="§c1" style="left:390px">BTS</div>'
          + '<div class="§chip §hot" id="§c2" style="left:720px">3 000 €</div>')
S2_JS = JS + """
      pre("yr", { opacity: 0, scale: 1.8 }); go("yr", { opacity: 1, scale: 1 }, at("2010") - 0.05, 0.16, "expo.in");
      tl.fromTo($("yr"), { x: 0 }, { x: 12, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, at("2010") + 0.12);
      flash(at("2010") + 0.1);
      popIn("c0", at("21") - 0.05, 0.6); popIn("c1", at("bts") - 0.05, 0.6); popIn("c2", at("3000") - 0.05, 0.6);
      tl.fromTo($("c2"), { scale: 1 }, { scale: 1.12, duration: 0.14, yoyo: true, repeat: 1, immediateRender: false }, at("euros"));
"""

# ---- la méthode : trois lignes cochées sur la voix
LOCK = '<path d="M40 64 H100 V122 H40 Z M52 64 V44 A18 18 0 0 1 88 44 V64 M70 86 V100"/>'
BOX = '<path d="M20 46 L70 22 L120 46 V100 L70 124 L20 100 Z M20 46 L70 70 L120 46 M70 70 V124"/>'
CARD = '<path d="M16 34 H124 V108 H16 Z M16 56 H124 M32 86 H64"/>'
ROWS5 = [("PAS DE STOCK", BOX, "stock"), ("PAS DE CRÉDIT", CARD, "crédit"), ("PAS D'ARGENT BLOQUÉ", LOCK, "bloqué")]
S5_HUD = FL + "".join(f'<div class="§row" id="§r{i}" style="top:{560 + i * 140}px"><svg class="§ri" viewBox="0 0 140 140">{ic}</svg><b>{t}</b>'
                      f'<div class="§bx"><i id="§f{i}"></i><svg id="§t{i}" viewBox="0 0 54 54">{TICK}</svg></div></div>' for i, (t, ic, _) in enumerate(ROWS5))
S5_JS = QJS + "".join(f"""      pre("r{i}", {{ opacity: 0, x: 90 }}); go("r{i}", {{ opacity: 1, x: 0 }}, at("{c}") - 0.12, 0.26, "expo.out");
      pre("f{i}", {{ opacity: 0 }}); go("f{i}", {{ opacity: 1 }}, at("{c}") + 0.12, 0.12);
      pre("t{i}", {{ opacity: 0, scale: 0.4 }}); go("t{i}", {{ opacity: 1, scale: 1 }}, at("{c}") + 0.14, 0.22, "back.out(3)");
""" for i, (_, _, c) in enumerate(ROWS5))

# ---- seize ans après : l'année défile de 2010 à 2026, puis les deux compteurs
S6_HUD = (FL + '<div id="§yr"><span id="§yv">2010</span></div>'
          + '<div class="§num" id="§n1" style="top:190px">+<span id="§v1">0</span> <small>AGENCES</small></div>'
          + '<div class="§num" id="§n2" style="top:306px;font-size:78px"><span id="§v2">0</span> <small>VOITURES / AN</small></div>')
S6_JS = JS + """
      function roll(id, a, b, t, d, fmt) { var o = { v: a };
        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,
          onUpdate: function () { $(id).textContent = fmt(Math.round(o.v)); } }, t); }
      function sp(n) { return String(n).replace(/\\B(?=(\\d{3})+(?!\\d))/g, " "); }
      tl.set($("yr"), { opacity: 1 }, 0); tl.fromTo($("yr"), { scale: 1.3 }, { scale: 1, duration: 0.4, ease: "expo.out", immediateRender: true }, 0);
      roll("yv", 2010, 2026, 0.15, 0.9, function (n) { return n; });
      flash(1.05); tl.fromTo($("yr"), { scale: 1 }, { scale: 1.15, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, 1.05);
      hideAt("yr", at("maintenant") - 0.1);
      pre("n1", { opacity: 0, y: 30 }); go("n1", { opacity: 1, y: 0 }, at("100") - 0.35, 0.25, "expo.out");
      roll("v1", 0, 100, at("100") - 0.35, 0.5, function (n) { return n; });
      pre("n2", { opacity: 0, y: 30 }); go("n2", { opacity: 1, y: 0 }, at("10000") - 0.35, 0.25, "expo.out");
      roll("v2", 0, 10000, at("10000") - 0.35, 0.7, sp);
      flash(at("10000") + 0.35);
"""

# ---- carton final : logo, VENDRE SANS ACHETER, ABONNE-TOI
S8_HUD = (FL + '<i id="§dim"></i><img id="§logo" src="assets/img/charte-logo.svg"><div id="§vsa">VENDRE<br>SANS ACHETER</div><i id="§rl"></i>'
          '<div id="§abo">ABONNE-TOI</div><svg id="§arr" viewBox="0 0 100 120"><path d="M50 10 V100 M18 70 L50 104 L82 70"/></svg>')
S8_JS = JS + """
      pre("dim", { opacity: 0 }); go("dim", { opacity: 0.86 }, at("sans") - 0.3, 0.4);
      pre("logo", { opacity: 0, scale: 1.08 }); go("logo", { opacity: 1, scale: 1 }, at("sans") - 0.2, 0.4, "expo.out");
      pre("vsa", { opacity: 0, y: 30 }); go("vsa", { opacity: 1, y: 0 }, at("sans") - 0.05, 0.3, "expo.out");
      tl.fromTo($("rl"), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, at("acheter") + 0.05);
      slam("abo", at("abonne-toi") - 0.05, { s: 1.3 }); flash(at("abonne-toi") - 0.05);
      pre("arr", { opacity: 0, y: -20 }); go("arr", { opacity: 1, y: 0 }, at("abonne-toi") + 0.3, 0.25);
      tl.fromTo($("arr"), { y: 0 }, { y: 18, duration: 0.3, yoyo: true, repeat: 5, ease: "sine.inOut", immediateRender: false }, at("abonne-toi") + 0.55);
"""

SCENES = [
 dict(id="01-hook", name="Accroche", window=(0, 5),
      sfx=HOOK + [("whoosh-short", "vivre", 1, -.1, .25), ("impact-bass-1", "vendant", 1, -.05, .22)],
      chunks=["C'est *pas* en achetant", "des voitures", "que tu vas en *vivre*.", "C'est en *vendant*", "celles des *autres*."],
      shots=[("h-casquette", None, "50% 50%"), ("h-ibiza", "voitures", "50% 50%"), ("h-karting", "vivre", "50% 50%"),
             ("h-trophees", "vendant", "50% 50%"), ("h-fauteuil", "autres", "50% 50%")],
      items=[T("PAS EN ACHETANT|DES VOITURES", None, 230, 92), T("EN VENDANT|CELLES DES AUTRES", "vendant", 230, 92)],
      extra=(CSS, FL, JS + '      flash(at("vendant") - 0.05);\n')),
 dict(id="02-2010", name="2010", window=(5, 11),
      sfx=[("whoosh-cinematic", "2010", 1, -.3, .2), ("impact-bass-2", "2010", 1, 0, .22), ("pop", "21", 1, -.05, .3), ("pop", "bts", 1, -.05, .3),
           ("click", "3000", 1, -.05, .35)],
      chunks=["En *2010*,", "j'avais *21* ans,", "un *BTS* en poche", "et seulement", "*3~000* euros", "pour me lancer."],
      shots=[("h-bureau", None, "50% 50%"), ("h-selfie", "21", "50% 50%"), ("h-lotus", "seulement", "50% 50%"), ("h-vide", "lancer", "50% 50%")],
      items=[], extra=(CSS, S2_HUD, S2_JS)),
 dict(id="03-premiere", name="Pas de deuxième voiture", window=(11, 19),
      sfx=[("whoosh-short", "beaucoup", 1, -.1, .25), ("impact-bass-1", "deuxième", 1, -.05, .22)],
      chunks=["Autant te dire", "qu'avec *3~000* euros,", "tu vas pas acheter", "*beaucoup* de voitures.", "Et *surtout*,", "tant que t'as pas vendu",
              "ta *première* voiture,", "tu peux pas", "en acheter", "une *deuxième*."],
      shots=[("h-vide", None, "50% 50%"), ("h-parking", "beaucoup", "50% 50%"), ("h-mathieu", "surtout", "50% 50%"), ("h-bureau", "première", "50% 50%"),
             ("h-selfie", "deuxième", "50% 50%")],
      items=[T("3 000 €|= PAS BEAUCOUP|DE VOITURES", "qu'avec", 220, 80), T("PAS VENDUE ?|PAS DE DEUXIÈME", "surtout", 230, 92)],
      extra=(CSS, FL, JS + '      flash(at("deuxième") - 0.05);\n')),
 dict(id="04-declic", name="Le déclic", window=(19, 23),
      sfx=[("whoosh-short", "pourquoi", 1, -.1, .25), ("impact-bass-2", "autres", 1, -.05, .24)],
      chunks=["Alors je me suis dit~:", "pourquoi *acheter*", "les voitures", "si je peux *vendre*", "celles des *autres*~?"],
      shots=[("h-lotus", None, "50% 50%"), ("h-mathieu", "vendre", "50% 50%")],
      items=[T("POURQUOI|ACHETER ?", "pourquoi", 230, 104), T("VENDRE CELLES|DES AUTRES", "vendre", 230, 96)],
      extra=(CSS, FL, JS + '      flash(at("autres") - 0.05);\n')),
 dict(id="05-methode", name="La méthode", window=(23, 33),
      sfx=[("whoosh-short", "particuliers", 1, -.1, .25), ("click", "tout", 1, 0, .3), ("pop", "commission", 1, -.05, .3),
           ("click", "stock", 1, .1, .4), ("click", "crédit", 1, .1, .4), ("impact-bass-1", "bloqué", 1, .1, .22)],
      chunks=["J'ai commencé à contacter", "des *particuliers*", "qui vendaient leur voiture,", "en leur proposant", "de m'occuper de *tout*",
              "à leur place.", "Et moi, je touchais", "une *commission*", "à chaque vente.", "Pas de *stock*.", "Pas de *crédit*.", "Pas d'argent *bloqué*."],
      shots=[("h-bureau", None, "50% 50%"), ("h-parking", "particuliers", "50% 50%"), ("h-mathieu", "proposant", "50% 50%"),
             ("h-selfie", "commission", "50% 50%"), ("h-vide", "stock", "50% 50%")],
      items=[T("CONTACTER|DES PARTICULIERS", "particuliers", 230, 92), T("JE M'OCCUPE|DE TOUT", "tout", 230, 92),
             T("UNE COMMISSION|À CHAQUE VENTE", "commission", 230, 92), T("ZÉRO|RISQUE", "stock", 230, 104)],
      extra=(CSS, S5_HUD, S5_JS)),
 dict(id="06-aujourdhui", name="Seize ans après", window=(33, 40),
      sfx=[("riser", None, 0, 0.0, .18), ("whoosh-cinematic", "maintenant", 1, -.2, .2), ("click", "100", 1, -.3, .35),
           ("impact-bass-1", "10000", 1, .3, .24)],
      chunks=["*Seize* ans après,", "la méthode", "n'a pas *changé*.", "Sauf que *maintenant*,", "c'est plus de", "*100* agences",
              "et *10~000* voitures", "vendues", "chaque *année*."],
      shots=[("h-fauteuil", None, "50% 50%"), ("h-couloir", "méthode", "50% 50%"), ("h-ibiza", "maintenant", "50% 50%"),
             ("h-karting", "100", "50% 50%"), ("h-trophees", "vendues", "50% 50%")],
      items=[T("MÊME|MÉTHODE", "changé", 200, 104)],
      extra=(CSS, S6_HUD, S6_JS + '      hideAt("i0", at("maintenant") - 0.1);\n')),
 dict(id="07-forge", name="FORGE", window=(40, 45.5),
      sfx=[("whoosh-short", "forge", 1, -.1, .25), ("pop", "parallèle", 1, -.05, .3)],
      chunks=["Et c'est *exactement*", "ce métier", "que je t'apprends", "avec *FORGE*.", "Un métier que tu peux", "même *commencer*",
              "en *parallèle*", "de ton boulot."],
      shots=[("h-reunion", None, "50% 50%"), ("h-polo", "forge", "50% 50%"), ("h-debout", "commencer", "50% 50%"),
             ("h-shenzhen", "parallèle", "50% 50%"), ("h-cactus", "boulot", "50% 50%")],
      items=[T("CE MÉTIER,|JE TE L'APPRENDS", "exactement", 230, 92), K("GUILLAUME HERBIN · FONDATEUR DE FORGE", "forge", 1170, 40),
             T("MÊME EN PARALLÈLE|DE TON BOULOT", "parallèle", 230, 88)],
      extra=(CSS, FL, JS)),
 dict(id="08-fin", name="Abonne-toi", window=(45.5, 49.5),
      sfx=[("whoosh-cinematic", "sans", 1, -.3, .2), ("impact-bass-2", "abonne-toi", 1, -.05, .24)],
      chunks=["Alors, si tu veux apprendre", "à vendre des voitures", "*sans* avoir à les acheter,", "*abonne-toi*."],
      shots=[("h-casquette", None, "50% 50%")], items=[], extra=(CSS, S8_HUD, S8_JS)),
]
