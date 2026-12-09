# Reel « Pose ces 3 questions avant de vendre la voiture de quelqu'un » (FORGE, version unique organique + pub, kit en bio).
# Fil conducteur : compteur 1/3, 2/3, 3/3 avec barre bronze sous la zone de sécurité du haut. Chaque question sur une carte
# crème avec icône au trait fin ; la question 3 a une carte plus grande, un flash et un son distinct.
# Derrière : plans d'objets et de détails (clés, compteurs, documents), jamais de personne ni de voiture entière.
# Réutilise le socle graphique du reel « vendeur » (fond, flash, téléphone du kit, icônes).
import os
os.environ.setdefault("FORGE_VARIANT", "orga")
exec(open("forge/specs/vendeur.py").read())
IMAGES = []
SPOKEN_SYL = {"3": 1}

Q = """
    .§cnt { position: absolute; left: 0; top: 236px; width: 1080px; text-align: center; font: 60px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;
      text-shadow: 0 4px 20px rgba(0,0,0,0.7); }
    .§trk { position: absolute; left: 290px; top: 316px; width: 500px; height: 10px; border-radius: 6px; background: rgba(248,246,243,0.22); overflow: hidden; }
    .§trk i { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: ⟦LINE⟧; transform-origin: 0 50%; }
    .§card { position: absolute; left: 80px; width: 920px; box-sizing: border-box; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 36px;
      padding: 38px 40px 38px 190px; font: 66px/1.04 ⟦FT⟧, sans-serif; box-shadow: 0 26px 80px rgba(0,0,0,0.55); opacity: 0; }
    .§card svg { position: absolute; left: 40px; top: 50%; width: 120px; height: 120px; margin-top: -60px; fill: none; stroke: #0A0A0A;
      stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }
    .§big { padding: 50px 46px 50px 200px; font-size: 76px; border: 8px solid ⟦LINE⟧; }
    .§li { position: absolute; width: 120px; height: 120px; overflow: visible; fill: none; stroke: ⟦TEXT⟧; stroke-width: 8;
      stroke-linecap: round; stroke-linejoin: round; opacity: 0; filter: drop-shadow(0 4px 14px rgba(0,0,0,0.7)); }
    .§qm { position: absolute; left: 0; top: 990px; width: 1080px; text-align: center; font: 210px/1 ⟦FT⟧, sans-serif; color: ⟦LINE⟧; opacity: 0;
      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }
    .§row { position: absolute; left: 90px; width: 900px; height: 110px; border-radius: 24px; background: rgba(10,10,10,0.72);
      border: 2px solid rgba(248,246,243,0.18); opacity: 0; }
    .§row svg.§ri { position: absolute; left: 26px; top: 15px; width: 80px; height: 80px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;
      stroke-linecap: round; stroke-linejoin: round; }
    .§row b { position: absolute; left: 136px; top: 0; line-height: 110px; font: 50px/110px ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; font-weight: inherit; }
    .§row .§bx { position: absolute; right: 24px; top: 20px; width: 70px; height: 70px; border: 5px solid ⟦TEXT⟧; border-radius: 14px; box-sizing: border-box; }
    .§row .§bx i { position: absolute; inset: -5px; border-radius: 14px; background: ⟦LINE⟧; opacity: 0; }
    .§row .§bx svg { position: absolute; left: 4px; top: 4px; width: 52px; height: 52px; fill: none; stroke: ⟦TEXT⟧; stroke-width: 9;
      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }
    .§tag { position: absolute; top: 880px; width: 440px; box-sizing: border-box; padding: 26px 20px; text-align: center; border: 5px solid ⟦LINE⟧;
      border-radius: 22px; background: rgba(10,10,10,0.84); font: 50px/1.08 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }
"""

KEY = '<circle cx="40" cy="70" r="26"/><path d="M66 70 H126 M106 70 V92 M120 70 V88"/>'
CLIP = '<path d="M34 26 H106 V128 H34 Z M56 16 H84 V36 H56 Z M52 70 L64 82 L88 56 M52 106 H88"/>'
LENS = '<circle cx="58" cy="58" r="36"/><path d="M84 84 L122 122"/>'
ENGINE = '<path d="M34 54 H50 V42 H78 V54 H98 L106 62 H118 V96 H106 L98 106 H46 L38 96 H34 Z M16 64 V92 M16 78 H34"/>'
WAVE = '<path d="M14 70 H30 L42 40 L56 102 L70 28 L84 112 L96 50 L108 70 H126"/>'
DOC = '<path d="M36 16 H86 L110 40 V126 H36 Z M86 16 V40 H110 M54 66 H92 M54 86 H92 M54 106 H78"/>'
BILL = '<path d="M36 16 H104 V126 L92 116 L80 126 L68 116 L56 126 L44 116 L36 122 Z M52 46 H88 M52 66 H88 M52 86 H74"/>'
TICK = '<path d="M8 28 L22 42 L46 12"/>'


def counter(n):
    lab = '<span id="§c3">3</span>' if n == 0 else "3"
    return (f'<div class="§cnt" id="§cnt">{n}/{lab}</div><div class="§trk"><i id="§bar" style="transform:scaleX({max(n - 1, 0) / 3})"></i></div>')


def card(cid, text, top, icon, big=False):
    return (f'<div class="§card{" §big" if big else ""}" id="§{cid}" style="top:{top}px">'
            f'<svg viewBox="0 0 140 140">{icon}</svg>{text}</div>')


QJS = JS + """
      function bar(n, t) { tl.fromTo($("bar"), { scaleX: (n - 1) / 3 }, { scaleX: n / 3, duration: 0.45, ease: "power3.out", immediateRender: false }, Math.max(0, t)); }
      function cardIn(id, t) { pre(id, { opacity: 0, x: -140, rotation: -2 }); go(id, { opacity: 1, x: 0, rotation: 0 }, t, 0.4, "expo.out"); }
"""

# ---- scène 1 : accroche, le « 3 » du compteur clignote sur « importante »
S1_HUD = FL + counter(0)
S1_JS = """
      for (var i = 0; i < 2; i++) {
        tl.set($("c3"), { color: "#8B7355", scale: 1.3 }, at("importante") + i * 0.26);
        tl.set($("c3"), { color: "#F8F6F3", scale: 1 }, at("importante") + 0.13 + i * 0.26);
      }
      tl.set($("c3"), { display: "inline-block" }, 0);
"""

# ---- scène 2 : combien de propriétaires (5 clés qui s'empilent, une par an, puis « ? »)
S2_HUD = (FL + counter(1) + card("q", "COMBIEN DE<br>PROPRIÉTAIRES ?", 420, KEY)
          + "".join(f'<svg class="§li" id="§k{i}" viewBox="0 0 140 140" style="left:{100 + i * 176}px;top:800px">{KEY}</svg>' for i in range(5))
          + '<div class="§qm" id="§qm">?</div>')
S2_JS = QJS + """
      bar(1, at("un") - 0.1);
      cardIn("q", at("combien") - 0.1);
      for (var i = 0; i < 5; i++) { pre("k" + i, { opacity: 0, y: -60, scale: 0.6 }); go("k" + i, { opacity: 1, y: 0, scale: 1 }, at("changé") + i * 0.17, 0.22, "back.out(2.4)"); }
      slam("qm", at("cache") - 0.05, { s: 1.6 });
      tl.to($("qm"), { rotation: 10, duration: 0.08, yoyo: true, repeat: 5, ease: "none" }, at("cache") + 0.2);
"""

# ---- scène 3 : l'état réel, checklist synchronisée sur la voix
ROWS = [("VOYANT ALLUMÉ", ENGINE, "voyant"), ("BRUIT", WAVE, "bruit"), ("CONTRÔLE TECHNIQUE", DOC, "contrôle"), ("FACTURES D'ENTRETIEN", BILL, "factures")]
S3_HUD = (FL + counter(2) + card("q", "ÉTAT, ENTRETIEN,<br>CONTRÔLE TECHNIQUE", 400, CLIP)
          + "".join(f'<div class="§row" id="§r{i}" style="top:{690 + i * 136}px"><svg class="§ri" viewBox="0 0 140 140">{ic}</svg><b>{t}</b>'
                    f'<div class="§bx"><i id="§f{i}"></i><svg id="§t{i}" viewBox="0 0 54 54">{TICK}</svg></div></div>' for i, (t, ic, _) in enumerate(ROWS)))
S3_JS = QJS + """
      bar(2, at("deux") - 0.1);
      cardIn("q", at("état") - 0.15);
      for (var i = 0; i < 4; i++) { pre("r" + i, { opacity: 0, x: 80 }); go("r" + i, { opacity: 1, x: 0 }, at("réel") + 0.1 + i * 0.09, 0.3, "expo.out"); }
""" + "".join(f"""      pre("f{i}", {{ opacity: 0 }}); go("f{i}", {{ opacity: 1 }}, at("{c}") - 0.02, 0.12);
      pre("t{i}", {{ opacity: 0, scale: 0.4 }}); go("t{i}", {{ opacity: 1, scale: 1 }}, at("{c}"), 0.22, "back.out(3)");
      tl.fromTo($("r{i}"), {{ scale: 1 }}, {{ scale: 1.04, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }}, at("{c}"));
""" for i, (_, _, c) in enumerate(ROWS))

# ---- scène 4 : la question 3, plus forte (grande carte, filet bronze, flash, son distinct), puis les deux profils
S4_HUD = (FL + counter(3) + card("q", "« COMMENT AVEZ-VOUS<br>ESTIMÉ VOTRE<br>VOITURE ? »", 400, LENS, big=True)
          + '<div class="§tag" id="§ta" style="left:80px">IL A REGARDÉ<br>LE MARCHÉ</div>'
          + '<div class="§tag" id="§tb" style="left:560px">IL A MIS LE PRIX<br>QU\'IL ESPÈRE</div>')
S4_JS = QJS + """
      bar(3, at("trois") - 0.1);
      tl.fromTo($("cnt"), { scale: 1 }, { scale: 1.35, duration: 0.14, yoyo: true, repeat: 1, immediateRender: false }, at("trois"));
      pre("q", { opacity: 0, scale: 1.35, filter: "blur(12px)" }); go("q", { opacity: 1, scale: 1, filter: "blur(0px)" }, at("comment") - 0.1, 0.3, "expo.out");
      flash(at("comment") - 0.1);
      tl.fromTo($("q"), { scale: 1 }, { scale: 1.03, duration: 0.5, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }, at("comment") + 0.5);
      popIn("ta", at("regardé") - 0.05);
      popIn("tb", at("mis") - 0.05);
      tl.fromTo($("ta"), { scale: 1 }, { scale: 1.06, duration: 0.15, yoyo: true, repeat: 1, immediateRender: false }, at("marché"));
      tl.fromTo($("tb"), { scale: 1 }, { scale: 1.06, duration: 0.15, yoyo: true, repeat: 1, immediateRender: false }, at("espère"));
      tl.fromTo($("q"), { y: 0 }, { y: -10, duration: 0.2, yoyo: true, repeat: 1, immediateRender: false }, at("discussion"));
"""

# ---- scène 5 : le kit, puis confiance et flèche vers la bio (le logo arrive sur le carton de fin)
S5B_CSS = """
    #§since { position: absolute; left: 0; top: 600px; width: 1080px; text-align: center; font: 76px/1.12 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0;
      text-shadow: 0 6px 30px rgba(0,0,0,0.7); }
    #§rl { position: absolute; left: 340px; top: 800px; width: 400px; height: 6px; background: ⟦LINE⟧; transform: scaleX(0); }
    #§arr { position: absolute; left: 480px; top: 250px; width: 120px; height: 150px; overflow: visible; fill: none; stroke: ⟦LINE⟧; stroke-width: 10;
      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }
"""
S5B_HUD = (FL + S5_HUD + '<div id="§since">DEPUIS 2010<br>+100 ACCOMPAGNÉS</div><i id="§rl"></i>'
           '<svg id="§arr" viewBox="0 0 120 150"><path d="M60 140 L60 14 M20 54 L60 14 L100 54"/></svg>')
S5B_JS = JS + """
      pre("tel", { opacity: 0, y: 160, rotation: -4 }); go("tel", { opacity: 1, y: 0, rotation: 0 }, at("grille") - 0.1, 0.5, "expo.out");
      tl.fromTo($("tel"), { scale: 1 }, { scale: 1.06, duration: 0.25, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false }, at("gratuit"));
      hideAt("tel", at("seize") - 0.12); hideAt("i0", at("seize") - 0.12);
      slam("since", at("seize") - 0.02, { s: 1.2 }); flash(at("seize") - 0.02);
      tl.fromTo($("rl"), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, at("seize") + 0.2);
      pre("arr", { opacity: 0 }); go("arr", { opacity: 1 }, at("kit", 2) - 0.05, 0.2);
      tl.fromTo($("arr"), { y: 0 }, { y: -28, duration: 0.3, yoyo: true, repeat: 5, ease: "sine.inOut", immediateRender: false }, at("kit", 2));
"""

SCENES = [
 dict(id="01-hook", name="Accroche", window=(0, 4), sfx=HOOK + [("ping", "importante", 1, 0, .22)],
      chunks=["*Pose* ces *3* questions", "avant d'accepter", "de vendre la voiture", "de *quelqu'un*.", "Reste bien", "jusqu'à la *dernière*,",
              "c'est la plus *importante*~!"],
      shots=[("deux-cles", None, "50% 50%"), ("cle-console", "voiture", "40% 50%"), ("compteur-nuit", "reste", "60% 50%"), ("cuir", "importante", "50% 50%")],
      items=[T("3 QUESTIONS AVANT|DE VENDRE LA VOITURE|D'UN AUTRE", None, 620, 112)], extra=(C + Q, S1_HUD, S1_JS)),
 dict(id="02-q1", name="Question 1 : propriétaires", window=(4, 10),
      chunks=["*Un*~:", "combien de *propriétaires*~?", "Une voiture", "qui a changé de main", "*tous* les ans,", "c'est une voiture", "qui *cache*",
              "quelque chose."],
      shots=[("cle-lunettes", None, "50% 50%"), ("calendrier", "changé", 1), ("jours", "ans", 2), ("loupe", "cache", 2)],
      items=[], extra=(C + Q, S2_HUD, S2_JS),
      sfx=[("whoosh-short", "combien", 1, -.15, .3), ("pop", "changé", 1, 0, .2), ("pop", "changé", 1, .34, .2), ("pop", "changé", 1, .68, .2),
           ("impact-bass-1", "cache", 1, -.05, .22)]),
 dict(id="03-q2", name="Question 2 : état réel", window=(10, 19),
      chunks=["*Deux*~:", "quel est son état *réel*~?", "*Voyant* allumé,", "*bruit*,", "contrôle *technique*,", "*factures* d'entretien~:",
              "tu veux tout savoir", "avant de prendre", "le *mandat*."],
      shots=[("compteurs", None, "50% 50%"), ("tableau-nuit", "voyant", 1), ("start", "bruit", "50% 50%"), ("contrat", "contrôle", 1),
             ("pages", "factures", 3), ("dossiers", "savoir", 4), ("tel-noir", "mandat", "50% 50%")],
      items=[], extra=(C + Q, S3_HUD, S3_JS),
      sfx=[("whoosh-short", "état", 1, -.2, .3), ("click", "voyant", 1, 0, .35), ("click", "bruit", 1, 0, .35), ("click", "contrôle", 1, 0, .35),
           ("click", "factures", 1, 0, .35)]),
 dict(id="04-q3", name="Question 3 : l'estimation", window=(19, 28),
      chunks=["*Trois*,", "la plus *importante*~:", "comment avez-vous *estimé*", "votre voiture", "avant de la mettre", "en *ligne*~?",
              "Sa réponse", "te dit *tout*~:", "s'il a regardé", "le *marché*,", "ou s'il a mis", "le prix", "qu'il *espère*.",
              "Et c'est elle", "qui ouvre", "la vraie *discussion*."],
      shots=[("molette", None, "50% 50%"), ("etiquette", "estimé", "40% 50%"), ("clavier", "ligne", 3), ("graphique", "regardé", 2),
             ("balance", "mis", "50% 50%"), ("sablier", "discussion", 3)],
      items=[], extra=(C + Q, S4_HUD, S4_JS),
      sfx=[("riser", "trois", 1, -.1, .18), ("impact-bass-2", "comment", 1, -.1, .26), ("sparkle", "comment", 1, 0, .2),
           ("pop", "regardé", 1, -.05, .28), ("pop", "mis", 1, -.05, .28)]),
 dict(id="05-kit", name="Le kit, confiance, bio", window=(28, 35),
      chunks=["Si tu veux vendre", "des voitures", "sans les *acheter*,", "la *grille* complète", "est dans mon", "kit *gratuit*.",
              "*Seize* ans de métier,", "le kit est en *bio*."],
      shots=[("portable-lampe", None, "50% 50%"), ("postits", "grille", "50% 50%"), ("tel-bureau", "gratuit", 6), ("cuir", "seize", "50% 50%")],
      items=[T("VENDRE DES VOITURES|SANS LES ACHETER", None, 330, 96)], extra=(C + Q + S5_CSS + S5B_CSS, S5B_HUD, S5B_JS),
      sfx=[("whoosh", "grille", 1, -.15, .25), ("chime", "gratuit", 1, 0, .22), ("impact-bass-1", "seize", 1, -.02, .2)]),
] + tail(6)
