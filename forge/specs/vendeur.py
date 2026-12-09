# Reel « Ce que tu ne dois surtout pas écrire à un vendeur » (FORGE, organique + pub Meta vers le kit gratuit).
# Tout est dessiné (bulle de message neutre, trait qui barre, icônes au trait fin, téléphone avec la couverture du kit) :
# aucune image de banque. Fond plus lumineux que les reels précédents (halo bronze large sur #0A0A0A).
# FORGE_VARIANT=pub (fin « juste en dessous », flèche vers le bas) ou orga (fin « en bio », flèche vers le haut).
import os
exec(open("forge/specs/_tail.py").read())
VARIANT = os.environ.get("FORGE_VARIANT", "pub")
IMAGES = []
SPOKEN_SYL = {"9000": 2, "8500": 4}

C = """
    #§ground { background: radial-gradient(ellipse 130% 75% at 50% 40%, #3b3229 0%, #221d18 48%, #100e0d 100%) !important; }
    .§num { position: absolute; left: 0; width: 1080px; text-align: center; font: 220px/1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; }
    .§bw { position: absolute; left: 100px; width: 880px; opacity: 0; }
    .§bh { display: flex; align-items: center; gap: 18px; margin: 0 0 16px 8px; font: 36px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; }
    .§bh i { display: inline-block; width: 58px; height: 58px; border-radius: 50%; border: 3px solid ⟦TEXT⟧; }
    .§bh b { font-weight: inherit; padding: 2px 8px; border-radius: 8px; }
    .§bub { position: relative; background: ⟦TEXT⟧; color: #0A0A0A; border-radius: 34px 34px 34px 8px; padding: 30px 38px;
      font: 56px/1.28 ⟦FU⟧, sans-serif; box-shadow: 0 24px 70px rgba(0,0,0,0.5); overflow: hidden; }
    .§ch { opacity: 0; }
    .§hl { border-radius: 8px; padding: 0 4px; }
    .§sk { position: absolute; left: -20px; right: -20px; top: 50%; height: 12px; margin-top: -6px; background: ⟦LINE⟧;
      border-radius: 8px; transform-origin: 0 50%; transform: rotate(-3deg) scaleX(0); }
    .§xt { position: absolute; left: 30px; width: 1020px; text-align: center; font: 92px/1.06 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;
      opacity: 0; text-shadow: 0 6px 30px rgba(0,0,0,0.6); }
    .§fl { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: ⟦TEXT⟧; opacity: 0; pointer-events: none; }
    .§vu { margin: 14px 12px 0 0; text-align: right; font: 34px/1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0; letter-spacing: 0.04em; }
    .§bg img, .§vid { filter: saturate(0.9) brightness(0.86) contrast(1.05) !important; }
    .§veil { background: linear-gradient(rgba(10,10,10,0.6) 0%, rgba(10,10,10,0.22) 28%, rgba(10,10,10,0.18) 55%, rgba(10,10,10,0.5) 74%, rgba(10,10,10,0.82) 100%) !important; }
    .§ico { position: absolute; left: 470px; width: 140px; height: 140px; overflow: visible; fill: none; stroke-linecap: round;
      stroke-linejoin: round; stroke-width: 11; opacity: 0; }
"""

JS = """
      function typeIn(id, t0, t1) {
        var cs = $(id).querySelectorAll(".§ch"), n = cs.length;
        for (var i = 0; i < n; i++) tl.set(cs[i], { opacity: 1 }, Math.max(0, t0 + (t1 - t0) * i / n));
      }
      function strikeIn(id, t) {
        tl.fromTo($(id), { scaleX: 0, rotation: -3 }, { scaleX: 1, rotation: -3, duration: 0.28, ease: "power3.out", immediateRender: false }, Math.max(0, t));
      }
      function popIn(id, t, s) { pre(id, { opacity: 0, scale: s || 0.9, y: 30 }); go(id, { opacity: 1, scale: 1, y: 0 }, t, 0.3, "back.out(1.6)"); }
      function hideAt(id, t) { go(id, { opacity: 0 }, t, 0.15); }
      function shake(id, t) { tl.fromTo($(id), { x: 0 }, { x: 16, duration: 0.045, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, Math.max(0, t)); }
      function flash(t) { tl.fromTo($("fl"), { opacity: 0.55 }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, Math.max(0, t)); }
"""


def chars(text):
    """text -> spans, one per character; [mot] = surligné (span .§hl id §hlN)"""
    out, k, hl = "", 0, False
    for c in text:
        if c == "[":
            out += f'<span class="§hl" id="§hl{k}">'; hl = True; continue
        if c == "]":
            out += "</span>"; k += 1; hl = False; continue
        out += f'<span class="§ch">{c}</span>' if c != " " else '<span class="§ch"> </span>'
    return out


def bubble(bid, text, top, pseudo=None, extra=""):
    head = f'<div class="§bh"><i></i><b id="§{bid}p">{pseudo}</b></div>' if pseudo else ""
    return (f'<div class="§bw" id="§{bid}" style="top:{top}px">{head}<div class="§bub" id="§{bid}b" {extra}>'
            f'<div id="§{bid}t">{chars(text)}</div><i class="§sk" id="§{bid}s"></i></div></div>')


CROSS = '<path d="M30 30 L110 110 M110 30 L30 110" stroke="⟦LINE⟧"/>'
CHECK = '<path d="M24 74 L58 108 L118 34" stroke="⟦TEXT⟧"/>'
PHONE_ICO = ('<path d="M44 18 Q34 18 32 30 Q30 64 52 92 Q76 122 108 124 Q122 124 122 112 L122 96 Q122 88 112 86 L96 82 '
             'Q88 80 84 88 L80 96 Q64 88 54 74 Q46 62 44 50 L52 46 Q60 42 58 34 L54 20 Q52 18 44 18 Z" stroke="⟦TEXT⟧" stroke-width="8"/>')


def ico(iid, path, top):
    return f'<svg class="§ico" id="§{iid}" viewBox="0 0 140 140" style="top:{top}px">{path}</svg>'


def xtitle(tid, text, top, size=92):
    return f'<div class="§xt" id="§{tid}" style="top:{top}px;font-size:{size}px">{text}</div>'


# ---- scène 2 : le prix
S2_HUD = ('<div class="§num" id="§n" style="top:300px">1</div>' + ico("x", CROSS, 270) + xtitle("xt", "UN PRIX<br>OU UNE ESTIMATION", 430)
          + bubble("b", "Bonjour, elle vaut 9 000 €, je vous en propose 8 500 €", 760))
S2_JS = JS + """
      popIn("n", at("un") - 0.1, 1.2);
      popIn("b", at("prix") - 0.05);
      typeIn("b", at("elle") - 0.1, atEnd("8500"));
      strikeIn("bs", at("tu") - 0.05); shake("b", at("tu"));
      hideAt("n", at("chiffre") - 0.1);
      pre("x", { opacity: 0, scale: 0.6 }); go("x", { opacity: 1, scale: 1 }, at("chiffre"), 0.25, "back.out(2)"); draw("x", at("chiffre"), 0.3);
      slam("xt", at("chiffre") + 0.12); flash(at("chiffre"));
"""

# ---- scène 3 : le prénom
S3_HUD = ('<div class="§num" id="§n" style="top:300px">2</div>' + ico("x", CROSS, 270) + xtitle("xt", "UN PRÉNOM<br>INVENTÉ", 430)
          + bubble("b", "Bonjour [Julien], votre voiture m'intéresse beaucoup…", 740, pseudo="auto_45")[:-6] + '<div class="§vu" id="§vu">Vu · pas de réponse</div></div>')
S3_JS = JS + """
      popIn("n", at("deux") - 0.1, 1.2);
      popIn("b", at("deux") + 0.15);
      typeIn("b", at("deux") + 0.3, at("prénom") + 0.4);
      // le prénom clignote en bronze, le pseudo s'allume
      for (var i = 0; i < 3; i++) {
        tl.set($("hl0"), { backgroundColor: "rgba(139,115,85,0.55)" }, at("prénom") + 0.45 + i * 0.3);
        tl.set($("hl0"), { backgroundColor: "rgba(139,115,85,0)" }, at("prénom") + 0.6 + i * 0.3);
      }
      tl.fromTo($("bp"), { backgroundColor: "rgba(139,115,85,0)" }, { backgroundColor: "rgba(139,115,85,0.6)", duration: 0.2, immediateRender: false }, at("pseudo") - 0.1);
      strikeIn("bs", at("copié-collé") - 0.05); shake("b", at("copié-collé"));
      pre("vu", { opacity: 0 }); go("vu", { opacity: 1 }, at("répond") - 0.05, 0.2);
      hideAt("n", at("copié-collé") - 0.1);
      pre("x", { opacity: 0, scale: 0.6 }); go("x", { opacity: 1, scale: 1 }, at("copié-collé"), 0.25, "back.out(2)"); draw("x", at("copié-collé"), 0.3);
      slam("xt", at("copié-collé") + 0.12); flash(at("copié-collé"));
"""

# ---- scène 4 : le pavé, puis la règle
PAVE = ("Bonjour, je me permets de vous contacter car je suis un professionnel de la vente automobile depuis plusieurs "
        "années. Je vous propose un accompagnement complet : estimation, photos, rédaction de l'annonce, visites, essais, "
        "négociation, paiement sécurisé, démarches administratives, livraison, et je peux également vous aider pour "
        "votre prochain véhicule si vous le souhaitez, n'hésitez pas à me contacter pour en savoir plus sur mes services…")
S4_HUD = ('<div class="§num" id="§n" style="top:300px">3</div>' + ico("x", CROSS, 270) + xtitle("xt", "UN PAVÉ", 440, 120)
          + bubble("b", PAVE, 640, extra='style="max-height:560px;font-size:48px"')
          + ico("v", CHECK, 300) + xtitle("vt", "UN SEUL BUT :<br>L'APPEL", 470, 120)
          + '<svg class="§ico" id="§ph" viewBox="0 0 140 140" style="top:800px;left:430px;width:220px;height:220px">' + PHONE_ICO + '</svg>')
S4_JS = JS + """
      popIn("n", at("trois") - 0.1, 1.2);
      popIn("b", at("pavé") - 0.1);
      typeIn("b", at("pavé"), at("service") + 0.4);
      // le pavé défile : le texte remonte dans la bulle
      tl.fromTo($("bt"), { y: 0 }, { y: -420, duration: 1.4, ease: "none", immediateRender: false }, at("explique"));
      strikeIn("bs", at("ton", 2) - 0.05); shake("b", at("ton", 2));
      hideAt("n", at("ton", 2) - 0.1);
      pre("x", { opacity: 0, scale: 0.6 }); go("x", { opacity: 1, scale: 1 }, at("ton", 2), 0.25, "back.out(2)"); draw("x", at("ton", 2), 0.3);
      slam("xt", at("ton", 2) + 0.12); flash(at("ton", 2));
      // coupe franche vers la règle
      hideAt("b", at("seul") - 0.12); hideAt("x", at("seul") - 0.12); hideAt("xt", at("seul") - 0.12);
      pre("v", { opacity: 0, scale: 0.6 }); go("v", { opacity: 1, scale: 1 }, at("seul"), 0.25, "back.out(2)"); draw("v", at("seul"), 0.3);
      slam("vt", at("seul") + 0.08, { s: 1.3 }); flash(at("seul"));
      pre("ph", { opacity: 0, scale: 0.7, rotation: -12 }); go("ph", { opacity: 1, scale: 1, rotation: 0 }, at("appel") - 0.05, 0.35, "back.out(2)");
      tl.to($("ph"), { rotation: 8, duration: 0.07, yoyo: true, repeat: 7, ease: "none" }, at("téléphone"));
"""

# ---- scène 5 : le kit, dans un téléphone dessiné au trait
S5_CSS = """
    #§tel { position: absolute; left: 340px; top: 580px; width: 400px; height: 670px; border: 8px solid ⟦TEXT⟧; border-radius: 56px;
      opacity: 0; box-shadow: 0 30px 80px rgba(0,0,0,0.55); background: #0A0A0A; overflow: hidden; }
    #§tel:before { content: ""; position: absolute; left: 150px; top: 18px; width: 104px; height: 22px; border-radius: 12px; background: ⟦TEXT⟧; }
    #§cov { position: absolute; left: 28px; top: 90px; right: 28px; bottom: 40px; border: 2px solid ⟦LINE⟧; border-radius: 18px;
      background: radial-gradient(ellipse at 50% 30%, #2e271f 0%, #0A0A0A 75%); text-align: center; }
    #§cov img { width: 210px; margin-top: 70px; }
    #§cov .k1 { font: 30px/1.2 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; letter-spacing: 0.1em; margin-top: 70px; }
    #§cov .k2 { font: 56px/1.02 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; margin-top: 16px; padding: 0 20px; }
    #§cov .k3 { width: 140px; height: 5px; background: ⟦LINE⟧; margin: 26px auto 0; }
    #§cov .k4 { font: 28px/1.2 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; margin-top: 22px; letter-spacing: 0.08em; }
"""
S5_HUD = ('<div id="§tel"><div id="§cov"><div class="k1" style="margin-top:120px">LE KIT DE</div>'
          '<div class="k2">L\'INTERMÉDIAIRE AUTOMOBILE</div><div class="k3"></div><div class="k4">GRATUIT</div></div></div>')
S5_JS = """
      pre("tel", { opacity: 0, y: 160, rotation: -4 }); go("tel", { opacity: 1, y: 0, rotation: 0 }, at("j'ai") - 0.1, 0.5, "expo.out");
      tl.fromTo($("tel"), { scale: 1 }, { scale: 1.06, duration: 0.25, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false }, at("gratuit"));
"""

# ---- scène 6 : appel à l'action (le logo n'arrive que sur le carton de fin)
UP = VARIANT == "orga"
S6_CSS = """
    #§since { position: absolute; left: 0; top: 520px; width: 1080px; text-align: center; font: 64px/1.15 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0;
      text-shadow: 0 6px 30px rgba(0,0,0,0.7); }
    #§rl { position: absolute; left: 340px; top: 700px; width: 400px; height: 5px; background: ⟦LINE⟧; transform: scaleX(0); }
    #§arr { position: absolute; left: 480px; width: 120px; height: 150px; overflow: visible; fill: none; stroke: ⟦LINE⟧; stroke-width: 10;
      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }
"""
ARROW = ('<svg id="§arr" viewBox="0 0 120 150" style="top:' + ("240" if UP else "1130") + 'px">'
         + ('<path d="M60 140 L60 14 M20 54 L60 14 L100 54"/>' if UP else '<path d="M60 10 L60 136 M20 96 L60 136 L100 96"/>') + '</svg>')
S6_HUD = ('<div id="§since">DEPUIS 2010<br>PLUS DE 100 ACCOMPAGNÉS</div><i id="§rl"></i>' + ARROW)
S6_JS = """
      slam("since", 0.02, { s: 1.15 });
      tl.fromTo($("rl"), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, 0.25);
      pre("arr", { opacity: 0 }); go("arr", { opacity: 1 }, at("kit") - 0.05, 0.2);
      tl.fromTo($("arr"), { y: 0 }, { y: """ + ("-28" if UP else "28") + """, duration: 0.3, yoyo: true, repeat: 5, ease: "sine.inOut", immediateRender: false }, at("kit"));
"""

FL = '<i class="§fl" id="§fl"></i>'
END_W = ["Le kit est", "disponible en *bio*."] if UP else ["Le kit est", "juste en *dessous*."]
TYPE = ("typing", None, 0, 0.0, .18)
SCENES = [
 dict(id="01-hook", name="Accroche", window=(0, 5), sfx=HOOK,
      chunks=["Ce que tu ne dois", "*surtout* pas écrire", "à un *vendeur*,", "si tu veux vendre", "sa voiture", "à sa place."],
      shots=[("tel-noir", None, "50% 50%"), ("clavier", "vendeur", 2), ("tel-bureau", "voiture", 1)], items=[T("NE JAMAIS ÉCRIRE|ÇA À UN VENDEUR", None, 640, 128)], extra=(C, FL, "")),
 dict(id="02-prix", name="Erreur 1 : le prix", window=(5, 12),
      chunks=["*Un*~:", "un *prix*.", "«~Elle vaut *9~000*~»,", "«~je vous en propose", "*8~500*~».", "Tu viens de lui donner", "un chiffre",
              "contre lequel *négocier*,", "et tu ne verras *jamais*", "la voiture."],
      shots=[("etiquette", None, "40% 50%"), ("calculatrice", "8500", 2), ("balance", "chiffre", "50% 50%"), ("cadenas", "jamais", "50% 50%")], items=[], extra=(C, FL + S2_HUD, S2_JS),
      sfx=[("pop", "prix", 1, -.05, .3), ("typing", "elle", 1, -.1, .2), ("click", "tu", 1, -.05, .35), ("impact-bass-1", "chiffre", 1, 0, .2)]),
 dict(id="03-prenom", name="Erreur 2 : le prénom", window=(12, 18),
      chunks=["*Deux*~:", "son *prénom*,", "alors que tu ne vois", "qu'un *pseudo*.", "Ça sent le message", "*copié-collé*,", "il ne répond *pas*."],
      shots=[("bureau-tel", None, "40% 50%"), ("portable-lampe", "pseudo", "45% 50%"), ("horloge", "répond", 1)], items=[], extra=(C, FL + S3_HUD, S3_JS),
      sfx=[("pop", "deux", 1, .15, .3), ("typing", "deux", 1, .3, .2), ("click", "copié-collé", 1, -.05, .35), ("impact-bass-1", "copié-collé", 1, 0, .2)]),
 dict(id="04-pave", name="Erreur 3 : le pavé, puis la règle", window=(18, 26),
      chunks=["*Trois*~:", "un *pavé*", "qui explique", "tout ton *service*.", "Ton message", "a un seul *but*~:", "obtenir un *appel*.",
              "Le reste se dit", "au *téléphone*."],
      shots=[("pages", None, 2), ("dossiers", "service", 2), ("sablier", "seul", 2), ("tel-noir", "appel", "50% 50%"), ("clavier", "reste", 5)], items=[], extra=(C, FL + S4_HUD, S4_JS),
      sfx=[("pop", "pavé", 1, -.1, .3), ("typing", "pavé", 1, 0, .2), ("click", "ton", 2, -.05, .35), ("impact-bass-2", "seul", 1, 0, .22),
           ("notification", "appel", 1, -.05, .25)]),
 dict(id="05-kit", name="Le kit", window=(26, 33),
      chunks=["Si tu veux vendre", "des voitures", "sans les *acheter*,", "j'ai mis les messages", "qui obtiennent", "des *appels*", "dans un kit *gratuit*."],
      shots=[("portable-lampe", None, "50% 50%"), ("postits", "messages", "50% 50%"), ("tel-bureau", "gratuit", 6)], items=[T("VENDRE DES VOITURES|SANS LES ACHETER", None, 330, 96)], extra=(C + S5_CSS, FL + S5_HUD, S5_JS),
      sfx=[("whoosh", "j'ai", 1, -.15, .25), ("chime", "gratuit", 1, 0, .22)]),
 dict(id="06-fin", name="Confiance et appel à l'action", window=(33, 38),
      chunks=END_W,
      shots=[("sablier", None, 6)], items=[], extra=(C + S6_CSS, FL + S6_HUD, S6_JS),
      sfx=[("whoosh-cinematic", None, 0, 0.0, .2)]),
] + tail(7)
