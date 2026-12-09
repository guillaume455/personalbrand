# Reel « 3 moteurs avec lesquels je ne prends aucun risque » (FORGE, sujet expert pour faire commenter les passionnés).
# Pas de kit ni d'abonnement : un seul appel à l'action, le commentaire. Vraies photos de voitures équipées de ces moteurs
# (Wikimedia Commons et Flickr sous licence libre, plaques floutées, auteur et licence crédités sous chaque photo,
# préparées par forge/make_wm.py en banque/forge/wm-*.jpg). Compteur 1/3, 2/3, 3/3 comme le reel « 3 questions ».
import os
exec(open("forge/specs/questions.py").read())
IMAGES = []
Q = Q + """
    .§bg img, .§vid { filter: saturate(0.95) brightness(1.0) contrast(1.04) !important; }
"""
SPOKEN_SYL = {"3": 1, "12": 3, "14": 3, "n47": 4, "tsi": 3, "bmw": 3, "puretech": 2}


def engine(n):
    return (C + Q, FL + counter(n), QJS + f'      bar({n}, at("numéro") - 0.1);\n      tl.fromTo($("cnt"), {{ scale: 1 }}, {{ scale: 1.3, duration: 0.14, yoyo: true, repeat: 1, immediateRender: false }}, at("numéro"));\n')


END_CSS = """
    #§logo { position: absolute; left: 290px; top: 380px; width: 500px; opacity: 0; }
    #§ask { position: absolute; left: 0; top: 640px; width: 1080px; text-align: center; font: 120px/1.02 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0;
      text-shadow: 0 6px 30px rgba(0,0,0,0.6); }
    #§rl { position: absolute; left: 340px; top: 920px; width: 400px; height: 6px; background: ⟦LINE⟧; transform: scaleX(0); }
    #§com { position: absolute; left: 0; top: 960px; width: 1080px; text-align: center; font: 52px/1.1 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧;
      letter-spacing: 0.06em; opacity: 0; }
    #§bub2 { position: absolute; left: 470px; top: 1060px; width: 140px; height: 140px; overflow: visible; fill: none; stroke: ⟦LINE⟧; stroke-width: 9;
      stroke-linecap: round; stroke-linejoin: round; opacity: 0; }
"""
END_HUD = (FL + '<img id="§logo" src="assets/img/charte-logo.svg"><div id="§ask">TU EN AS<br>DÉJÀ EU UN ?</div><i id="§rl"></i>'
           '<div id="§com">DIS-LE EN COMMENTAIRE</div>'
           '<svg id="§bub2" viewBox="0 0 140 140"><path d="M20 28 H120 V96 H62 L36 120 V96 H20 Z M44 54 H96 M44 72 H80"/></svg>')
END_JS = JS + """
      pre("logo", { opacity: 0, scale: 1.08 }); go("logo", { opacity: 1, scale: 1 }, 0.0, 0.35, "expo.out");
      slam("ask", at("toi") - 0.05, { s: 1.2 }); flash(at("toi") - 0.05);
      tl.fromTo($("rl"), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, at("toi") + 0.25);
      pre("com", { opacity: 0, y: 20 }); go("com", { opacity: 1, y: 0 }, at("dis-le") - 0.05, 0.3);
      pre("bub2", { opacity: 0, scale: 0.5 }); go("bub2", { opacity: 1, scale: 1 }, at("commentaire") - 0.1, 0.3, "back.out(2.4)");
      tl.fromTo($("bub2"), { y: 0 }, { y: -16, duration: 0.3, yoyo: true, repeat: 5, ease: "sine.inOut", immediateRender: false }, at("commentaire") + 0.3);
"""

SCENES = [
 dict(id="01-hook", name="Accroche", window=(0, 5), sfx=HOOK + [("whoosh-short", "pourtant", 1, -.1, .25), ("impact-bass-1", "milliers", 1, 0, .2)],
      chunks=["Il y a *trois* moteurs", "avec lesquels", "je ne prends", "*aucun* risque.", "Et pourtant,", "il y en a des *milliers*",
              "sur les sites", "d'*annonces*."],
      shots=[("wm-pt208a", None, "50% 50%"), ("wm-e90a", "pourtant", "50% 50%"), ("wm-golf6", "milliers", "50% 50%"), ("wm-ptc3", "d'annonces", "50% 50%")],
      items=[T("3 MOTEURS|AVEC LESQUELS|JE NE PRENDS AUCUN RISQUE", None, 250, 86), T("ET POURTANT,|DES MILLIERS EN VENTE", "pourtant", 300, 86)],
      extra=(C + Q, FL, JS)),
 dict(id="02-puretech", name="1 : PureTech", window=(5, 15),
      chunks=["Numéro *un*~:", "le *1.2* PureTech", "à *courroie*.", "Sa courroie de distribution", "*baigne* dans l'huile", "et peut se *désagréger*",
              "prématurément.", "Mes deux *réflexes*~:", "vérifier l'état", "de la *distribution*", "et l'historique", "des *vidanges*."],
      shots=[("wm-pt208a", None, "50% 50%"), ("wm-ptc3", "baigne", "50% 50%"), ("wm-pt308", "réflexes", "50% 50%"), ("wm-pt208b", "vidanges", "50% 50%")],
      items=[T("1.2 PURETECH|À COURROIE", "puretech", 370, 84), T("COURROIE|DANS L'HUILE", "baigne", 370, 84),
             T("DISTRIBUTION|+ VIDANGES", "réflexes", 370, 84)],
      extra=engine(1),
      sfx=[("whoosh-short", "un", 1, -.15, .3), ("pop", "baigne", 1, -.05, .25), ("click", "réflexes", 1, 0, .35)]),
 dict(id="03-n47", name="2 : BMW N47", window=(15, 25),
      chunks=["Numéro *deux*~:", "le diesel", "BMW *N47*.", "Sa chaîne de distribution", "est située", "à l'*arrière* du moteur.", "En cas de *casse*,",
              "la facture peut atteindre", "plusieurs *milliers* d'euros.", "Je vérifie *systématiquement*", "son historique", "de *distribution*."],
      shots=[("wm-e90a", None, "50% 50%"), ("wm-e87", "l'arrière", "50% 50%"), ("wm-e90b", "casse", "50% 50%"), ("wm-e90a", "vérifie", "50% 50%")],
      items=[T("BMW N47|DIESEL", "n47", 370, 96), T("CHAÎNE À L'ARRIÈRE|DU MOTEUR", "l'arrière", 370, 80),
             T("CASSE : PLUSIEURS|MILLIERS D'EUROS", "casse", 370, 80), T("HISTORIQUE|DE DISTRIBUTION", "vérifie", 370, 84)],
      extra=engine(2),
      sfx=[("whoosh-short", "deux", 1, -.15, .3), ("impact-bass-1", "casse", 1, -.03, .22), ("click", "vérifie", 1, 0, .35)]),
 dict(id="04-tsi", name="3 : TSI à chaîne", window=(25, 37),
      chunks=["Numéro *trois*~:", "les anciens", "*1.2* et *1.4* TSI", "à *chaîne*.", "Leur chaîne de distribution", "peut *s'allonger*.", "Mon *réflexe*~?",
              "Toujours démarrer", "le moteur à *froid*.", "Un bruit *métallique*", "pendant quelques secondes~?", "*Méfiance*."],
      shots=[("wm-golf6", None, "50% 50%"), ("wm-fabia", "s'allonger", "50% 50%"), ("compteur-nuit", "froid", "60% 50%"), ("pieces", "métallique", "50% 50%"),
             ("wm-golf6", "méfiance", "50% 50%")],
      items=[T("ANCIENS 1.2 ET 1.4|TSI À CHAÎNE", "tsi", 370, 84), T("LA CHAÎNE|PEUT S'ALLONGER", "s'allonger", 370, 84),
             T("DÉMARRAGE|À FROID", "froid", 600, 120), T("BRUIT MÉTALLIQUE ?", "métallique", 600, 100), T("MÉFIANCE", "méfiance", 370, 120)],
      extra=engine(3),
      sfx=[("whoosh-short", "trois", 1, -.15, .3), ("click", "froid", 1, 0, .35), ("glitch-1", "métallique", 1, 0, .22), ("impact-bass-2", "méfiance", 1, -.03, .24)]),
 dict(id="05-lecon", name="La leçon", window=(37, 47),
      chunks=["Le *problème*,", "ce n'est pas forcément", "de vendre ces voitures.", "C'est de les vendre", "sans connaître", "leurs *faiblesses*.",
              "Parce que dans l'automobile,", "c'est souvent", "ce que tu ne *vérifies* pas", "qui te coûte", "le plus *cher*."],
      shots=[("dossiers", None, 3), ("loupe", "faiblesses", 3), ("pieces", "l'automobile", "50% 50%"), ("cle-console", "vérifies", "40% 50%")],
      items=[T("LE PROBLÈME, CE N'EST PAS|DE VENDRE CES VOITURES", "problème", 600, 76), T("C'EST DE NE PAS CONNAÎTRE|LEURS FAIBLESSES", "faiblesses", 600, 76),
             T("CE QUE TU NE VÉRIFIES PAS|TE COÛTE LE PLUS CHER", "vérifies", 600, 80)],
      extra=(C + Q, FL, JS + '      flash(at("cher") - 0.05);\n'),
      sfx=[("whoosh", "faiblesses", 1, -.15, .22), ("impact-bass-1", "cher", 1, -.05, .22)]),
 dict(id="06-fin", name="Commentaire", window=(47, 51),
      chunks=["Et *toi*,", "tu en as déjà eu un~?", "Dis-le", "en *commentaire*."],
      shots=[], items=[], extra=(C + Q + END_CSS, END_HUD, END_JS),
      sfx=[("whoosh-cinematic", None, 0, 0.0, .2), ("pop", "commentaire", 1, -.1, .3)]),
]
