exec(open("forge/specs/_tail.py").read())
IMAGES = []
SPOKEN_SYL = {}
N = lambda c: ("impact-bass-1", c, 1, -.1, .2)
SCENES = [
 dict(id="01-hook", name="Hook", window=(0, 6), sfx=HOOK, chunks=["Tu vends", "une voiture", "à un *particulier*~?", "Sans ces *cinq* papiers,", "la vente peut", "se retourner", "contre *toi*."],
      shots=[("signature", None, 0), ("remise-cles", "cinq", 0), ("tampon", "retourner", 0)],
      items=[T("TU VENDS À|UN PARTICULIER ?", None, 330, 100), B("5 PAPIERS", "cinq", 820, 170), ST("SINON : CONTRE TOI", "retourner", 1170)]),
 dict(id="02-carte-grise", name="La carte grise", window=(6, 13), chunks=["*Un*~:", "la *carte~grise*,", "barrée,", "avec la mention", "«~vendu~le~»,", "la date,", "l'heure,", "et ta *signature*."],
      shots=[("tampon-doc", None, "50% 50%"), ("stylo", "barrée", "50% 50%"), ("signature", "date", 2)],
      items=[B("1", "un", 260, 240, "n"), T("LA CARTE GRISE", "cartegrise", 560), K("BARRÉE · « VENDU LE » · DATE · HEURE", "barrée", 1040, 50), K("+ TA SIGNATURE", "signature")],
      sfx=[N("un")]),
 dict(id="03-cession", name="Le certificat de cession", window=(13, 18), chunks=["*Deux*~:", "le certificat", "de *cession*,", "en deux exemplaires,", "un pour toi,", "un pour l'acheteur."],
      shots=[("calc-docs", None, "50% 50%"), ("echange-cles", "exemplaires", 0)],
      items=[B("2", "deux", 260, 240, "n"), T("LE CERTIFICAT|DE CESSION", "cession", 560, 96), K("2 EXEMPLAIRES : TOI + L'ACHETEUR", "exemplaires")],
      sfx=[N("deux")]),
 dict(id="04-ct", name="Le contrôle technique", window=(18, 23), chunks=["*Trois*~:", "le *contrôle~technique*", "de moins de *six* mois,", "si la voiture", "a plus de quatre ans."],
      shots=[("diagnostic", None, 0), ("compteur", "si", "50% 50%")],
      items=[B("3", "trois", 260, 240, "n"), T("CONTRÔLE TECHNIQUE", "contrôletechnique", 560, 96), K("MOINS DE 6 MOIS", "six"), K("SI LA VOITURE A PLUS DE 4 ANS", "si")],
      sfx=[N("trois")]),
 dict(id="05-histovec", name="Le rapport Histovec", window=(23, 36), chunks=["*Quatre*~:", "le rapport *Histovec*,", "de moins de quinze jours,", "plutôt qu'un simple", "non-gage.", "C'est le rapport", "*officiel* de l'État~:", "il prouve que la voiture", "n'est ni gagée", "ni *bloquée*,", "et il montre", "tout son *historique*.", "C'est plus sérieux,", "et plus *complet*."],
      shots=[("clavier", None, 4), ("tel-bureau", "plutôt", 0), ("cadenas", "prouve", "50% 50%"), ("dossiers", "historique", 0), ("tampon", "sérieux", 3)],
      items=[B("4", "quatre", 260, 240, "n"), T("RAPPORT HISTOVEC", "histovec", 560, 96), K("MOINS DE 15 JOURS", "quinze"), K("LE RAPPORT OFFICIEL DE L'ÉTAT", "officiel"), K("NI GAGÉE · NI BLOQUÉE", "prouve"), K("+ TOUT SON HISTORIQUE", "historique"), ST("PLUS SÉRIEUX", "sérieux", 1170)],
      sfx=[N("quatre"), ("impact-bass-2", "sérieux", 1, -.1, .2)]),
 dict(id="06-declaration", name="La déclaration de cession", window=(36, 44), chunks=["*Cinq*~:", "la *déclaration* de cession", "en ligne,", "dans les quinze jours.", "Tant qu'elle", "n'est pas faite,", "les *amendes* de l'acheteur", "arrivent chez *toi*."],
      shots=[("portable-lampe", None, "50% 50%"), ("horloge", "quinze", 0), ("route-nuit", "amendes", 0), ("cle-gris", "toi", "50% 50%")],
      items=[B("5", "cinq", 260, 240, "n"), T("DÉCLARATION|DE CESSION", "déclaration", 560, 96), K("EN LIGNE · SOUS 15 JOURS", "ligne"), ST("SINON : SES AMENDES CHEZ TOI", "amendes", 1170)],
      sfx=[N("cinq"), ("impact-bass-2", "amendes", 1, -.1, .2)]),
 dict(id="07-bonus", name="Carnet et factures", window=(44, 50), chunks=["Et donne", "le *carnet* d'entretien", "et les *factures*~:", "c'est ce qui fait", "la *différence*", "à la revente."],
      shots=[("cle-lunettes", None, "50% 50%"), ("deux-cles", "différence", "50% 50%")],
      items=[T("+ CARNET|+ FACTURES", "carnet", 330, 100), K("LA DIFFÉRENCE À LA REVENTE", "différence")]),
] + tail(8)
