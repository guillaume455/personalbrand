exec(open("forge/specs/_tail.py").read())
IMAGES = []
SPOKEN_SYL = {}
N = lambda c: ("impact-bass-1", c, 1, -.1, .2)
SCENES = [
 dict(id="01-hook", name="Hook", window=(0, 7), chunks=["Ta voiture est en vente", "sur les sites d'annonces", "depuis un *mois*,", "et ton téléphone", "ne *sonne* pas~?", "Le problème,", "c'est le *prix*."],
      shots=[("annonces-tel", None, 0), ("tel-noir", "téléphone", "50% 50%"), ("etiquette", "problème", "50% 50%")],
      items=[T("1 MOIS EN LIGNE|0 APPEL", None, 330, 110), B("LE PRIX", "prix", 820, 170)],
      sfx=HOOK + [("impact-bass-2", "prix", 1, -.1, .22)]),
 dict(id="02-construit", name="Le bon prix se construit", window=(7, 11), chunks=["Le bon prix", "ne se *devine* pas.", "Il se *construit*", "en *trois* étapes."],
      shots=[("calculatrice", None, 0), ("postits", "construit", "50% 50%")],
      items=[T("LE BON PRIX", None, 330, 110), T("IL SE CONSTRUIT", "construit", 330, 110), K("EN 3 ÉTAPES", "trois")]),
 dict(id="03-cote", name="La cote", window=(11, 15), chunks=["*Un*~:", "la *cote*,", "pour avoir", "un ordre de grandeur.", "Juste un ordre", "de *grandeur*."],
      shots=[("compteur", None, "50% 50%"), ("graphique", "juste", 0)],
      items=[B("1", "un", 260, 240, "n"), T("LA COTE", "cote", 560), K("UN ORDRE DE GRANDEUR. C'EST TOUT.", "juste")],
      sfx=[N("un")]),
 dict(id="04-comparables", name="Les annonces comparables", window=(15, 26), chunks=["*Deux*~:", "les annonces *comparables*.", "Même modèle,", "même motorisation,", "même kilométrage,", "à peu près le même âge.", "Et regarde surtout", "celles qui disparaissent *vite*~:", "ce sont elles", "qui se *vendent*."],
      shots=[("aerien-rangees", None, 0), ("annonces-tel", "modèle", 3), ("rue-garees", "kilométrage", 0), ("photo-rouge", "regarde", 0), ("remise-cles", "vendent", 0)],
      items=[B("2", "deux", 260, 240, "n"), T("LES ANNONCES|COMPARABLES", "comparables", 560, 92), K("MODÈLE · MOTEUR · KM · ÂGE", "modèle"), K("CELLES QUI PARTENT VITE", "disparaissent"), ST("CE SONT ELLES QUI SE VENDENT", "vendent", 1170)],
      sfx=[N("deux")]),
 dict(id="05-ta-voiture", name="Ta voiture à toi", window=(26, 38), chunks=["*Trois*~:", "ta voiture à *toi*.", "Son historique,", "ses factures,", "ses défauts,", "mais surtout", "ses *équipements*", "et ses *options*.", "Chaque point se défend", "face à un acheteur,", "ou se paie en *remise*."],
      shots=[("voiture-grise", None, "50% 50%"), ("dossiers", "historique", 2), ("carrosserie", "défauts", "50% 50%"), ("volant", "surtout", "50% 50%"), ("molette", "options", "50% 50%"), ("poignee-mains", "chaque", 0), ("calc-voiture", "remise", "50% 50%")],
      items=[B("3", "trois", 260, 240, "n"), T("TA VOITURE À TOI", "toi", 560), K("HISTORIQUE · FACTURES · DÉFAUTS", "historique"), K("SURTOUT : ÉQUIPEMENTS + OPTIONS", "surtout"), ST("SINON : EN REMISE", "remise", 1170)],
      sfx=[N("trois")]),
 dict(id="06-vieillit", name="L'annonce vieillit", window=(38, 44), chunks=["Une annonce trop *chère*", "ne fait pas que dormir.", "Elle *vieillit*.", "Et une annonce qui vieillit,", "tout le monde", "la *négocie*."],
      shots=[("sablier", None, 0), ("horloge", "vieillit", 0), ("calculatrice", "tout", 4)],
      items=[T("TROP CHÈRE ?", "chère"), T("ELLE VIEILLIT", "vieillit"), K("ET TOUT LE MONDE LA NÉGOCIE", "négocie")]),
 dict(id="07-bon-prix", name="Le bon prix", window=(44, 51), chunks=["Le bon prix,", "c'est celui qui fait", "*sonner* le téléphone", "dans la première *semaine*,", "et qui déclenche", "des *discussions*."],
      shots=[("homme-tel", None, 0), ("echange-cles", "discussions", 0)],
      items=[T("LE BON PRIX :", None), K("LE TÉLÉPHONE SONNE EN 1 SEMAINE", "semaine"), K("ET ÇA DISCUTE", "discussions")]),
] + tail(8)
