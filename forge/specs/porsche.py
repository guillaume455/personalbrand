exec(open("forge/specs/_tail.py").read())
IMAGES = [PO + f for f in ["20140530_170820.jpg", "20140606_174128.jpg", "20140606_174140.jpg", "20140606_174216.jpg", "20140606_174224.jpg", "20140607_183242.jpg"]]
SPOKEN_SYL = {"911": 4, "997": 7, "2": 1, "1": 1, "25": 3, "44000": 5, "52000": 5}
SCENES = [
 dict(id="01-hook", name="Hook", window=(0, 3), sfx=HOOK, chunks=["L'annonce", "que personne", "ne voulait."],
      shots=[("20140606_174224.jpg", None, "50% 50%"), ("20140606_174216.jpg", "personne", "50% 50%")],
      items=[T("L'ANNONCE|QUE PERSONNE|NE VOULAIT", None, 330, 112)]),
 dict(id="02-warnings", name="Les warnings", window=(3, 11), chunks=["Des photos *ratées*.", "Un vendeur *pressé*,", "qui connaît mal sa voiture,", "qu'on n'arrive pas", "à avoir au téléphone.", "*Cinq* raisons", "de passer son chemin."],
      shots=[("20140606_174216.jpg", None, "50% 50%"), ("20140607_183242.jpg", "vendeur", "50% 50%"), ("20140606_174128.jpg", "téléphone", "50% 50%"), ("20140606_174224.jpg", "cinq", "50% 50%")],
      items=[ST("PHOTOS RATÉES", "ratées"), ST("VENDEUR PRESSÉ", "pressé"), ST("INJOIGNABLE", "téléphone"), T("5 RAISONS|DE PASSER", "cinq")]),
 dict(id="03-sauf", name="Sauf que", window=(11, 17), chunks=["Sauf que", "ces cinq warnings", "portaient tous", "sur le *vendeur*.", "Sur la voiture,", "il n'y en avait *aucun*.", "Encore fallait-il", "aller *vérifier*."],
      shots=[("20140606_174128.jpg", None, "50% 50%"), ("20140606_174224.jpg", "voiture", "50% 50%"), ("20140606_174140.jpg", "encore", "50% 50%")],
      items=[T("TOUS SUR|LE VENDEUR", "vendeur"), T("SUR LA VOITURE :|AUCUN", "aucun"), T("ENCORE FALLAIT-IL|VÉRIFIER", "vérifier", 330, 96)]),
 dict(id="04-dossier", name="Le dossier", window=(17, 23), chunks=["Carnet d'entretien", "à *jour*.", "Contrôle technique", "*vierge*.", "Rappel constructeur", "effectué.", "Historique *complet*."],
      shots=[("20140606_174140.jpg", None, "50% 50%"), ("20140607_183242.jpg", "contrôle", "50% 50%"), ("20140606_174216.jpg", "rappel", "50% 50%"), ("20140606_174128.jpg", "historique", "50% 50%")],
      items=[K("CARNET À JOUR", "carnet", 700, 64), K("CONTRÔLE TECHNIQUE VIERGE", "contrôle", 800, 64, "k2"), K("RAPPEL EFFECTUÉ", "rappel", 900, 64, "k3"), K("HISTORIQUE COMPLET", "historique", 1000, 64, "k4")]),
 dict(id="05-voiture", name="La voiture", window=(23, 30), chunks=["Une *911*,", "type 997,", "phase *2*.", "Celle où le fameux problème", "des phases 1", "n'existe plus."],
      shots=[("20140606_174216.jpg", None, "50% 50%"), ("20140606_174224.jpg", "celle", "50% 50%")],
      items=[T("911 TYPE 997|PHASE 2", "911"), K("LE PROBLÈME DES PHASES 1 N'EXISTE PLUS", "problème", 1040, 48)]),
 dict(id="06-reve", name="Le rêve", window=(30, 39), chunks=["J'avais *25* ans.", "C'était ma première Porsche,", "un *rêve*.", "*44~000* euros.", "Je l'ai gardée deux ans,", "et je l'ai revendue", "*52~000*."],
      shots=[("20140530_170820.jpg", None, "40% 50%"), ("20140606_174128.jpg", "44000", "50% 50%"), ("20140606_174216.jpg", "revendue", "50% 50%")],
      items=[K("25 ANS", "25", 700, 80), ST("UN RÊVE", "rêve"), B("44 000 €", "44000"), K("GARDÉE DEUX ANS", "gardée"), B("52 000 €", "52000")]),
 dict(id="07-lecon", name="La leçon", window=(39, 47), chunks=["La *leçon*~:", "une mauvaise annonce", "n'est pas", "une mauvaise *voiture*.", "La plupart des gens", "éliminent", "sur la *présentation*.", "Moi, je vérifie", "le *dossier*."],
      shots=[("20140606_174224.jpg", None, "50% 50%"), ("20140607_183242.jpg", "plupart", "50% 50%"), ("20140606_174140.jpg", "moi", "50% 50%")],
      items=[T("MAUVAISE ANNONCE|N'EST PAS|MAUVAISE VOITURE", "mauvaise", 300, 92), K("LA PLUPART ÉLIMINENT SUR LA PRÉSENTATION", "plupart", 1040, 46), T("MOI, JE VÉRIFIE|LE DOSSIER", "moi")]),
 dict(id="08-vendre", name="Quand tu vends", window=(47, 56), chunks=["Et quand c'est toi", "qui *vends*,", "retiens l'inverse~:", "ton annonce,", "c'est la première chose", "qu'on *juge*.", "De bonnes photos", "et un dossier complet,", "c'est ce qui fait *vendre*."],
      shots=[("20140606_174128.jpg", None, "50% 50%"), ("20140606_174216.jpg", "photos", "50% 50%"), ("20140606_174224.jpg", "vendre", "50% 50%")],
      items=[T("QUAND C'EST TOI|QUI VENDS", "vends"), T("TON ANNONCE|EST JUGÉE EN PREMIER", "juge", 330, 96), K("BONNES PHOTOS + DOSSIER COMPLET", "photos"), T("C'EST CE QUI|FAIT VENDRE", "vendre")]),
] + tail(9)
