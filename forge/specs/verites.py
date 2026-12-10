# Reel « 3 vérités que personne ne te raconte » sur le métier (FORGE). Demande : plus coloré, moins triste, très animé.
# Rythme : scènes crème lumineuses (typo cinétique, graphique, tampons, texte foncé) en alternance avec des photos et
# vidéos plein cadre plus claires et plus saturées que les reels précédents ; aucun plan répété ; compteur 1/3, 2/3, 3/3.
# Un seul appel à l'action : la question en commentaire. Logo (version foncée) uniquement sur le carton final crème.
import os
exec(open("forge/specs/questions.py").read())
IMAGES = []
SPOKEN_SYL = {"40": 2, "16": 1, "3": 1}

V = Q + """
    #§ground { background: radial-gradient(ellipse 130% 80% at 50% 38%, #5a4a39 0%, #2c241d 55%, #15110e 100%) !important; }
    .§bg img, .§vid { filter: saturate(1.18) brightness(1.06) contrast(1.05) !important; }
    .§veil { background: linear-gradient(rgba(10,10,10,0.55) 0%, rgba(10,10,10,0.0) 24%, rgba(10,10,10,0.0) 52%, rgba(10,10,10,0.62) 63%,
      rgba(10,10,10,0.7) 76%, rgba(10,10,10,0.75) 100%) !important; }
    .§chunk { text-shadow: 0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7); }
    #§cream { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0;
      background: radial-gradient(ellipse 120% 80% at 50% 36%, #FFFFFF 0%, #F8F6F3 50%, #E9E0D2 100%); }
    #§cream i { position: absolute; border-radius: 50%; background: rgba(139,115,85,0.16); }
    .§dk { position: absolute; left: 0; width: 1080px; text-align: center; font-family: ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; line-height: 1; }
    .§br { color: ⟦LINE⟧; }
    .§ul { position: absolute; height: 12px; border-radius: 8px; background: ⟦LINE⟧; transform: scaleX(0); transform-origin: 0 50%; }
    .§stp { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }
    .§stp span { display: inline-block; padding: 14px 40px 8px; border: 10px solid ⟦LINE⟧; border-radius: 18px; font: 120px/1 ⟦FT⟧, sans-serif;
      color: ⟦LINE⟧; background: rgba(248,246,243,0.94); transform: rotate(-8deg); box-shadow: 0 24px 70px rgba(0,0,0,0.35); }
    .§tg { position: absolute; left: 110px; width: 860px; box-sizing: border-box; padding: 22px 30px; border-radius: 26px; background: ⟦TEXT⟧;
      color: #0A0A0A; font: 58px/1 ⟦FT⟧, sans-serif; box-shadow: 0 20px 60px rgba(0,0,0,0.45); opacity: 0; overflow: hidden; }
    .§tg em { position: absolute; left: 20px; right: 20px; top: 50%; height: 10px; margin-top: -5px; border-radius: 6px; background: ⟦LINE⟧;
      transform: scaleX(0); transform-origin: 0 50%; font-style: normal; }
"""
CREAM = '<div id="§cream"><i style="left:-180px;top:-160px;width:620px;height:620px"></i><i style="left:760px;top:1380px;width:520px;height:520px"></i></div>'
# crème : la couche passe devant les photos, les sous-titres passent en noir
VJS = QJS + """
      function creamOn(t, d) { tl.fromTo($("cream"), { opacity: 0 }, { opacity: 1, duration: d === undefined ? 0.16 : d, immediateRender: t <= 0 }, Math.max(0, t));
        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#0A0A0A", textShadow: "none" }, Math.max(0, t)); }
      function creamOff(t) { tl.fromTo($("cream"), { opacity: 1 }, { opacity: 0, duration: 0.14, immediateRender: false }, t);
        tl.set(root.querySelectorAll(".sub-chunk"), { color: "#F8F6F3", textShadow: "0 0 3px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9), 0 0 36px rgba(0,0,0,0.7)" }, t); }
      function punch(id, t, s) { tl.fromTo($(id), { scale: 1 }, { scale: s || 1.12, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, Math.max(0, t)); }
      function roll(id, a, b, t, d, fmt) { var o = { v: a };
        tl.fromTo(o, { v: a }, { v: b, duration: d, ease: "power2.out", immediateRender: false,
          onUpdate: function () { $(id).textContent = fmt ? fmt(Math.round(o.v)) : Math.round(o.v); } }, Math.max(0, t)); }
      function ulIn(id, t) { tl.fromTo($(id), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }
"""


def engine(n, cue):
    return VJS + f'      bar({n}, at("{cue}") - 0.1);\n      punch("cnt", at("{cue}"), 1.35);\n'


# ---- 1 : accroche sur crème. 0 → 40 H (horloge), puis 0 € tamponné ; la crème s'ouvre sur « bienvenue »
CLOCK = '<circle cx="70" cy="70" r="56"/><path id="§hh" d="M70 70 V36"/><path id="§mh" d="M70 70 H100"/>'
S1_HUD = (CREAM + '<svg id="§clk" viewBox="0 0 140 140" style="position:absolute;left:440px;top:300px;width:200px;height:200px;overflow:visible;fill:none;'
          'stroke:#0A0A0A;stroke-width:9;stroke-linecap:round;opacity:0">' + CLOCK + '</svg>'
          '<div class="§dk" id="§h" style="top:540px;font-size:300px"><span id="§hv">0</span> H</div>'
          '<div class="§dk" id="§sem" style="top:860px;font-size:64px">DANS LA SEMAINE</div>'
          '<div class="§stp" id="§eur" style="top:1010px"><span>0 € GAGNÉ</span></div>' + FL)
S1_JS = VJS + """
      creamOn(0, 0);
      tl.set($("clk"), { opacity: 1 }, 0); tl.fromTo($("clk"), { scale: 0.4, rotation: -30 }, { scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2)", immediateRender: true }, 0);
      tl.fromTo($("hh"), { rotation: 0 }, { rotation: 720, svgOrigin: "70 70", duration: 1.6, ease: "power2.inOut", immediateRender: true }, 0.1);
      tl.fromTo($("mh"), { rotation: 0 }, { rotation: 4320, svgOrigin: "70 70", duration: 1.6, ease: "power2.inOut", immediateRender: true }, 0.1);
      tl.set($("h"), { opacity: 1 }, 0); roll("hv", 0, 40, 0.15, Math.max(0.6, at("heures") - 0.1), null);
      punch("h", at("heures"), 1.1);
      pre("sem", { opacity: 0, y: 30 }); go("sem", { opacity: 1, y: 0 }, at("semaine") - 0.1, 0.25, "expo.out");
      pre("eur", { opacity: 0, scale: 2 }); go("eur", { opacity: 1, scale: 1 }, at("euro") - 0.1, 0.16, "expo.in");
      shake("eur", at("euro") + 0.06); flash(at("euro") + 0.06);
      creamOff(at("bienvenue") - 0.05); flash(at("bienvenue") - 0.05);
      ["clk", "h", "sem", "eur"].forEach(function (id) { tl.fromTo($(id), { opacity: 1 }, { opacity: 0, duration: 0.1, immediateRender: false }, at("bienvenue") - 0.05); });
"""

# ---- 3 : vérité 1, les trois étapes se cochent puis tout est tamponné ANNULÉE
STEPS = [("PHOTOS", "photos"), ("ANNONCE", "l'annonce"), ("ACHETEUR TROUVÉ", "acheteur")]
S3_HUD = (FL + counter(1) + "".join(
    f'<div class="§row" id="§r{i}" style="top:{620 + i * 140}px"><svg class="§ri" viewBox="0 0 140 140">{ic}</svg><b>{t}</b>'
    f'<div class="§bx"><i id="§f{i}"></i><svg id="§t{i}" viewBox="0 0 54 54">{TICK}</svg></div></div>'
    for i, ((t, _), ic) in enumerate(zip(STEPS, [LENS, DOC, KEY])))
    + '<div class="§stp" id="§ann" style="top:760px"><span>ANNULÉE</span></div>')
S3_JS = engine(1, "première") + "".join(f"""      popIn("r{i}", at("{c}") - 0.12, 0.7);
      pre("f{i}", {{ opacity: 0 }}); go("f{i}", {{ opacity: 1 }}, at("{c}") + 0.15, 0.12);
      pre("t{i}", {{ opacity: 0, scale: 0.4 }}); go("t{i}", {{ opacity: 1, scale: 1 }}, at("{c}") + 0.17, 0.22, "back.out(3)");
""" for i, (_, c) in enumerate(STEPS)) + """
      pre("ann", { opacity: 0, scale: 2.2 }); go("ann", { opacity: 1, scale: 1 }, at("garder") - 0.08, 0.16, "expo.in");
      flash(at("garder") + 0.08); shake("ann", at("garder") + 0.1);
      for (var i = 0; i < 3; i++) tl.fromTo($("r" + i), { opacity: 1 }, { opacity: 0.35, duration: 0.2, immediateRender: false }, at("garder") + 0.05);
"""

# ---- 4 : vérité 2, trois cartes barrées puis « NON. » sur crème
TAGS = [("TROP CHÈRE", "chère"), ("NE SE VEND PAS", "modèle"), ("REFUSE DE NÉGOCIER", "négocier")]
S4_HUD = (FL + counter(2) + "".join(f'<div class="§tg" id="§g{i}x" style="top:{640 + i * 150}px">{t}<em id="§s{i}"></em></div>' for i, (t, _) in enumerate(TAGS))
          + CREAM + '<div class="§dk" id="§non" style="top:600px;font-size:340px">NON<span class="§br">.</span></div>'
          '<i class="§ul" id="§nul" style="left:300px;top:960px;width:480px"></i>'
          '<div class="§dk" id="§sav" style="top:1030px;font-size:66px">SAVOIR LE DIRE</div>')
S4_JS = engine(2, "deuxième") + "".join(f"""      pre("g{i}x", {{ opacity: 0, x: -160, rotation: -3 }}); go("g{i}x", {{ opacity: 1, x: 0, rotation: 0 }}, at("{c}") - 0.15, 0.3, "expo.out");
      tl.fromTo($("s{i}"), {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.22, ease: "power3.out", immediateRender: false }}, at("{c}") + 0.35);
""" for i, (_, c) in enumerate(TAGS)) + """
      creamOn(at("non") - 0.12);
      pre("non", { opacity: 0, scale: 2.4 }); go("non", { opacity: 1, scale: 1 }, at("non") - 0.08, 0.16, "expo.in"); shake("non", at("non") + 0.08);
      ulIn("nul", at("non") + 0.2);
      pre("sav", { opacity: 0, y: 24 }); go("sav", { opacity: 1, y: 0 }, at("non") + 0.3, 0.25, "expo.out");
"""

# ---- 5 : vérité 3 sur crème, deux semaines en barres (0 puis 3 ventes), chance barrée, RÉGULARITÉ
S5_CSS = """
    .§cnt { color: #0A0A0A !important; text-shadow: none !important; }
    .§trk { background: rgba(10,10,10,0.14) !important; }
    .§wk { position: absolute; top: 1020px; width: 300px; text-align: center; font: 50px/1 ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; }
    .§wv { position: absolute; top: 470px; width: 300px; text-align: center; font: 150px/1 ⟦FT⟧, sans-serif; color: #0A0A0A; opacity: 0; }
    .§bar { position: absolute; width: 220px; border-radius: 22px 22px 6px 6px; transform: scaleY(0); transform-origin: 50% 100%; }
    .§base { position: absolute; left: 110px; top: 1000px; width: 860px; height: 8px; border-radius: 4px; background: #0A0A0A; opacity: 0; }
"""
S5_HUD = (CREAM + FL + counter(3)
          + '<div class="§dk" id="§sv" style="top:470px;font-size:104px">DES SEMAINES<br><span class="§br">SANS VENTE</span></div>'
          + '<i class="§base" id="§base"></i>'
          + '<i class="§bar" id="§b0" style="left:190px;top:960px;height:40px;background:rgba(10,10,10,0.18)"></i>'
          + '<i class="§bar" id="§b1" style="left:670px;top:640px;height:360px;background:#8B7355"></i>'
          + '<div class="§wv" id="§v0" style="left:150px;top:780px">0</div><div class="§wv br" id="§v1" style="left:630px;color:#8B7355">3</div>'
          + '<div class="§wk" id="§k0" style="left:150px">SEMAINE 1</div><div class="§wk" id="§k1" style="left:630px">SEMAINE 2</div>'
          + '<div class="§dk" id="§ch" style="top:470px;font-size:96px">LA CHANCE<i class="§ul" id="§chs" style="left:250px;top:44px;width:580px;background:#0A0A0A"></i></div>'
          + '<div class="§dk" id="§reg" style="top:640px;font-size:132px">LA <span class="§br">RÉGULARITÉ</span></div>'
          + '<i class="§ul" id="§rul" style="left:140px;top:800px;width:800px"></i>')
S5_JS = VJS + """
      creamOn(0, 0); bar(3, at("troisième") - 0.1); punch("cnt", at("troisième"), 1.35);
      pre("sv", { opacity: 0, scale: 1.4 }); go("sv", { opacity: 1, scale: 1 }, at("troisième") + 0.35, 0.2, "expo.out"); hideAt("sv", at("suivante") - 0.2);
      pre("base", { opacity: 0 }); go("base", { opacity: 1 }, at("semaines") - 0.2, 0.2);
      pre("k0", { opacity: 0, y: 20 }); go("k0", { opacity: 1, y: 0 }, at("semaines") - 0.1, 0.2);
      tl.fromTo($("b0"), { scaleY: 0 }, { scaleY: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }, at("aucune"));
      popIn("v0", at("aucune"), 0.5); shake("v0", at("vente") + 0.05);
      pre("k1", { opacity: 0, y: 20 }); go("k1", { opacity: 1, y: 0 }, at("suivante") - 0.15, 0.2);
      tl.fromTo($("b1"), { scaleY: 0 }, { scaleY: 1, duration: 0.45, ease: "back.out(1.6)", immediateRender: false }, at("faire") - 0.05);
      pre("v1", { opacity: 0, y: 60 }); go("v1", { opacity: 1, y: 0 }, at("faire"), 0.3, "back.out(2)");
      roll("v1", 0, 3, at("faire"), 0.4, null); flash(at("trois") + 0.05);
      var out = at("différence") - 0.15;
      ["base", "b0", "b1", "v0", "v1", "k0", "k1"].forEach(function (id) { tl.fromTo($(id), { opacity: 1 }, { opacity: 0, duration: 0.15, immediateRender: false }, out); });
      pre("ch", { opacity: 0, scale: 1.3 }); go("ch", { opacity: 1, scale: 1 }, at("chance") - 0.1, 0.2, "expo.out");
      ulIn("chs", at("chance") + 0.25);
      pre("reg", { opacity: 0, scale: 2 }); go("reg", { opacity: 1, scale: 1 }, at("régularité") - 0.08, 0.16, "expo.in");
      shake("reg", at("régularité") + 0.08); flash(at("régularité") + 0.05); ulIn("rul", at("régularité") + 0.25);
"""

# ---- 6 : le modèle, checklist cochée puis COMPÉTENCES > CAPITAL
ROWS6 = [("PAS DE STOCK", '<path d="M20 46 L70 22 L120 46 V100 L70 124 L20 100 Z M20 46 L70 70 L120 46 M70 70 V124"/>', "stock"),
         ("PAS DE CRÉDIT", '<path d="M16 34 H124 V108 H16 Z M16 56 H124 M32 86 H64"/>', "crédit"),
         ("PAS D'ARGENT BLOQUÉ", '<path d="M40 64 H100 V122 H40 Z M52 64 V44 A18 18 0 0 1 88 44 V64 M70 86 V100"/>', "bloqué")]
S6_HUD = (FL + "".join(f'<div class="§row" id="§r{i}" style="top:{560 + i * 140}px"><svg class="§ri" viewBox="0 0 140 140">{ic}</svg><b>{t}</b>'
                       f'<div class="§bx"><i id="§f{i}"></i><svg id="§t{i}" viewBox="0 0 54 54">{TICK}</svg></div></div>' for i, (t, ic, _) in enumerate(ROWS6))
          + CREAM + '<div class="§dk" id="§cp" style="top:560px;font-size:120px">COMPÉTENCES</div>'
          '<div class="§dk" id="§gt" style="top:700px;font-size:150px;color:#8B7355">&gt;</div>'
          '<div class="§dk" id="§ca" style="top:870px;font-size:110px;color:rgba(10,10,10,0.45)">CAPITAL<i class="§ul" id="§cas" style="left:290px;top:48px;width:500px;background:#0A0A0A"></i></div>')
S6_JS = VJS + "".join(f"""      pre("r{i}", {{ opacity: 0, x: 90 }}); go("r{i}", {{ opacity: 1, x: 0 }}, at("{c}") - 0.15, 0.26, "expo.out");
      pre("f{i}", {{ opacity: 0 }}); go("f{i}", {{ opacity: 1 }}, at("{c}") + 0.1, 0.12);
      pre("t{i}", {{ opacity: 0, scale: 0.4 }}); go("t{i}", {{ opacity: 1, scale: 1 }}, at("{c}") + 0.12, 0.22, "back.out(3)");
""" for i, (_, _, c) in enumerate(ROWS6)) + """
      creamOn(at("compétences") - 0.25);
      pre("cp", { opacity: 0, scale: 1.8 }); go("cp", { opacity: 1, scale: 1 }, at("compétences") - 0.1, 0.16, "expo.in"); shake("cp", at("compétences") + 0.06);
      popIn("gt", at("pas", 4) - 0.05, 0.3);
      pre("ca", { opacity: 0, y: 30 }); go("ca", { opacity: 1, y: 0 }, at("capital") - 0.1, 0.22, "expo.out"); ulIn("cas", at("capital") + 0.2);
"""

# ---- 7 : fin, « argent facile » barré, UN VRAI MÉTIER, puis carton crème avec la question
S7_HUD = (FL + '<div class="§tg" id="§af" style="top:420px;text-align:center;font-size:72px">L\'ARGENT FACILE<em id="§afs"></em></div>'
          + CREAM + '<img id="§logo" src="assets/img/charte-logo-dk.svg" style="position:absolute;left:340px;top:330px;width:400px;opacity:0">'
          '<div class="§dk" id="§et" style="top:560px;font-size:180px">ET <span class="§br">TOI</span> ?</div>'
          '<div class="§dk" id="§q" style="top:780px;font-size:62px;line-height:1.12">UNE SEMAINE ENTIÈRE<br>SANS SAVOIR COMBIEN<br>TU VAS GAGNER ?</div>'
          '<div class="§dk" id="§com" style="top:1090px;font-size:44px;font-family:⟦FU⟧,sans-serif;letter-spacing:0.06em">DIS-LE EN COMMENTAIRE</div>'
          '<svg id="§bub2" viewBox="0 0 140 140" style="position:absolute;left:480px;top:1150px;width:120px;height:120px;overflow:visible;fill:none;'
          'stroke:#8B7355;stroke-width:10;stroke-linecap:round;stroke-linejoin:round;opacity:0"><path d="M20 28 H120 V96 H62 L36 120 V96 H20 Z M44 54 H96 M44 72 H80"/></svg>')
S7_JS = VJS + """
      popIn("af", at("facile") - 0.3, 0.7);
      tl.fromTo($("afs"), { scaleX: 0 }, { scaleX: 1, duration: 0.25, ease: "power3.out", immediateRender: false }, at("facile") + 0.15);
      hideAt("af", at("vrai") - 0.12);
      creamOn(at("toi") - 0.15);
      pre("logo", { opacity: 0, y: -20 }); go("logo", { opacity: 1, y: 0 }, at("toi") - 0.1, 0.3, "expo.out");
      pre("et", { opacity: 0, scale: 2 }); go("et", { opacity: 1, scale: 1 }, at("toi") - 0.05, 0.16, "expo.in"); shake("et", at("toi") + 0.1);
      pre("q", { opacity: 0, y: 30 }); go("q", { opacity: 1, y: 0 }, at("semaine") - 0.1, 0.3, "expo.out");
      pre("com", { opacity: 0 }); go("com", { opacity: 1 }, at("gagner") - 0.1, 0.3);
      pre("bub2", { opacity: 0, scale: 0.4 }); go("bub2", { opacity: 1, scale: 1 }, at("gagner"), 0.3, "back.out(2.4)");
      tl.fromTo($("bub2"), { y: 0 }, { y: -18, duration: 0.3, yoyo: true, repeat: 9, ease: "sine.inOut", immediateRender: false }, at("gagner") + 0.3);
"""

SCENES = [
 dict(id="01-hook", name="40 heures, 0 euro", window=(0, 6),
      sfx=HOOK + [("click", "heures", 1, -.05, .35), ("impact-bass-2", "euro", 1, -.05, .26), ("whoosh-short", "bienvenue", 1, -.15, .3)],
      chunks=["Tu peux travailler", "*40* heures", "dans la *semaine*", "et ne pas gagner", "un seul *euro*.", "Bienvenue", "dans le commerce", "*automobile*."],
      shots=[("showroom", None, 0), ("achat-concession", "commerce", 0)],
      items=[T("BIENVENUE DANS|LE COMMERCE AUTO", "bienvenue", 230, 92)],
      extra=(C + V, S1_HUD, S1_JS)),
 dict(id="02-intro", name="16 ans, 3 vérités", window=(6, 13),
      sfx=[("whoosh-short", "16", 1, -.1, .28), ("pop", "3", 1, -.05, .3), ("impact-bass-1", "personne", 1, -.05, .2)],
      chunks=["Ça fait *16* ans", "que je fais ce métier.", "Et il y a *3* vérités", "que *personne*", "ne te raconte", "avant de te *lancer*."],
      shots=[("h-polo", None, "50% 50%"), ("h-fauteuil", "métier", "50% 50%"), ("h-couloir", "personne", "50% 50%"), ("h-karting", "lancer", "50% 50%")],
      items=[T("16 ANS|DE MÉTIER", "16", 230, 110), T("3 VÉRITÉS|QU'ON NE TE DIT PAS", "3", 230, 96)],
      extra=(C + V, FL, VJS + '      flash(at("3") - 0.05);\n')),
 dict(id="03-rien", name="1 : travailler pour rien", window=(13, 23),
      sfx=[("whoosh-short", "première", 1, -.15, .3), ("click", "photos", 1, .15, .35), ("click", "l'annonce", 1, .15, .35),
           ("click", "acheteur", 1, .15, .35), ("impact-bass-2", "garder", 1, -.05, .26)],
      chunks=["La *première*~:", "tu vas parfois", "travailler pour *rien*.", "Tu fais les *photos*,", "tu prépares *l'annonce*,", "tu trouves un *acheteur*…",
              "Et au dernier moment,", "le propriétaire décide", "de *garder* sa voiture."],
      shots=[("photo-rouge", None, 0), ("photo-tel", "photos", 0), ("annonces-tel", "l'annonce", 0), ("echange-cles", "acheteur", 0), ("hesite", "moment", 0),
             ("cle-main", "garder", 0)],
      items=[T("TRAVAILLER|POUR RIEN", "rien", 380, 92)],
      extra=(C + V, S3_HUD, S3_JS + '      hideAt("i0", at("photos") - 0.15);\n')),
 dict(id="04-non", name="2 : savoir dire non", window=(23, 33),
      sfx=[("whoosh-short", "deuxième", 1, -.15, .3), ("pop", "chère", 1, -.1, .3), ("pop", "modèle", 1, -.1, .3), ("pop", "négocier", 1, -.1, .3),
           ("impact-bass-1", "non", 1, -.05, .28)],
      chunks=["La *deuxième*~:", "accepter tous les mandats", "est une *erreur*.", "Une voiture trop *chère*,", "un *modèle*", "qui ne se vend pas,",
              "un vendeur qui refuse", "de *négocier*.", "Parfois, pour gagner", "de l'argent,", "il faut savoir dire *non*."],
      shots=[("contrat", None, 0), ("etiquette", "chère", "50% 50%"), ("rue-garees", "modèle", 0), ("homme-tel", "vendeur", 0), ("calc-voiture", "parfois", "50% 50%")],
      items=[T("ACCEPTER TOUS|LES MANDATS ?", "accepter", 380, 92), T("ERREUR.", "erreur", 380, 120)],
      extra=(C + V, S4_HUD, S4_JS + '      hideAt("i1", at("chère") - 0.2);\n')),
 dict(id="05-regularite", name="3 : semaines sans vente", window=(33, 42),
      sfx=[("whoosh-short", "troisième", 1, -.15, .3), ("glitch-2", "aucune", 1, 0, .12), ("sparkle", "faire", 1, 0, .25), ("pop", "chance", 1, -.05, .3),
           ("impact-bass-2", "régularité", 1, -.05, .26)],
      chunks=["La *troisième*~:", "tu vas connaître", "des *semaines*", "sans *aucune* vente.", "Et la semaine *suivante*,", "tu peux en *faire* trois.",
              "Ce qui fait la *différence*,", "ce n'est pas la *chance*.", "C'est la *régularité*."],
      shots=[("calendrier", None, 0)], items=[],
      extra=(C + V + S5_CSS, S5_HUD, S5_JS)),
 dict(id="06-modele", name="Le modèle", window=(42, 52),
      sfx=[("whoosh-cinematic", "pourtant", 1, -.2, .2), ("click", "stock", 1, .1, .4), ("click", "crédit", 1, .1, .4), ("click", "bloqué", 1, .1, .4),
           ("impact-bass-1", "compétences", 1, -.05, .24)],
      chunks=["*Pourtant*,", "si je devais repartir", "de *zéro* demain,", "je choisirais encore", "ce *modèle*.", "Pas de *stock* à financer.",
              "Pas de *crédit*", "pour acheter des voitures.", "Pas d'argent *bloqué*.", "Tu gagnes grâce", "à tes *compétences*,", "pas grâce à ton *capital*."],
      shots=[("h-casquette", None, "50% 50%"), ("h-debout", "modèle", "50% 50%"), ("aerien-rangees", "stock", 0), ("parking-haut", "crédit", 0),
             ("h-cactus", "bloqué", "50% 50%")],
      items=[T("REPARTIR DE ZÉRO ?", "zéro", 230, 96), T("JE CHOISIRAIS|ENCORE CE MODÈLE", "choisirais", 230, 92)],
      extra=(C + V, S6_HUD, S6_JS + '      hideAt("i1", at("stock") - 0.2);\n')),
 dict(id="07-fin", name="Et toi ?", window=(52, 60),
      sfx=[("whoosh-short", "facile", 1, -.2, .25), ("impact-bass-2", "vrai", 1, -.05, .24), ("whoosh-cinematic", "toi", 1, -.3, .2),
           ("pop", "gagner", 1, 0, .3)],
      chunks=["Ce n'est pas", "de l'argent *facile*.", "C'est un *vrai* métier.", "Et ça s'apprend.", "Et *toi*,", "tu serais capable", "de travailler", "une *semaine* entière",
              "sans savoir", "combien tu vas *gagner*~?"],
      shots=[("h-reunion", None, "50% 50%"), ("h-shenzhen", "vrai", "50% 50%"), ("h-ibiza", "s'apprend", "50% 50%")],
      items=[T("UN VRAI|MÉTIER", "vrai", 230, 120), T("ET ÇA|S'APPREND", "s'apprend", 230, 120)],
      extra=(C + V, S7_HUD, S7_JS)),
]
