exec(open("forge/specs/_tail.py").read())
IMAGES = []
SPOKEN_SYL = {}
N = lambda c: ("impact-bass-1", c, 1, -.1, .2)
SCENES = [
 dict(id="01-hook", name="Hook", window=(0, 5), sfx=HOOK, chunks=["Tu vends une voiture~?", "Voici les *trois* arnaques", "que je vois encore", "trop *souvent*."],
      shots=[("appel-refuse", None, 0), ("cle-main", "trois", 0)],
      items=[T("TU VENDS|TA VOITURE ?", None, 330, 110), B("3 ARNAQUES", "trois", 820, 160), ST("ENCORE TROP SOUVENT", "souvent", 1170)]),
 dict(id="02-virement", name="Le faux virement", window=(5, 15), chunks=["*Un*~:", "le faux *virement*.", "L'acheteur te montre", "une *capture* d'écran,", "le virement est", "«~en~cours~».", "Tu ne donnes *jamais* les clés", "tant que l'argent", "n'apparaît pas", "sur ton *compte*."],
      shots=[("paiement", None, 0), ("tel-bureau", "capture", 0), ("cle-console", "jamais", "50% 50%"), ("tel-noir", "compte", "50% 50%")],
      items=[B("1", "un", 260, 240, "n"), T("LE FAUX VIREMENT", "virement", 560, 96), K("UNE CAPTURE D'ÉCRAN « EN COURS »", "capture"), ST("PAS D'ARGENT = PAS DE CLÉS", "jamais", 1170)],
      sfx=[N("un"), ("impact-bass-2", "jamais", 1, -.1, .2)]),
 dict(id="03-cheque", name="Le faux chèque de banque", window=(15, 26), chunks=["*Deux*~:", "le faux *chèque* de banque.", "Il ressemble parfaitement", "au vrai.", "Avant la remise des clés,", "tu *appelles*", "la banque émettrice.", "Avec le numéro", "que tu trouves *toi-même*,", "jamais celui écrit", "sur le chèque."],
      shots=[("signature", None, 0), ("tampon-doc", "ressemble", "50% 50%"), ("homme-tel", "appelles", 0), ("tel-bureau", "toi-même", 4)],
      items=[B("2", "deux", 260, 240, "n"), T("LE FAUX CHÈQUE|DE BANQUE", "chèque", 560, 92), K("APPELLE LA BANQUE ÉMETTRICE", "appelles"), ST("TON NUMÉRO, PAS LE SIEN", "toi-même", 1170)],
      sfx=[N("deux")]),
 dict(id="04-etranger", name="L'acheteur à l'étranger", window=(26, 34), chunks=["*Trois*~:", "l'acheteur à l'*étranger*.", "Il ne peut pas venir,", "il t'envoie un *transporteur*,", "et il te demande", "d'avancer les *frais*.", "C'est toujours *non*."],
      shots=[("route-nuit", None, 0), ("depanneuse", "transporteur", 0), ("calc-docs", "frais", "50% 50%"), ("cadenas", "non", "50% 50%")],
      items=[B("3", "trois", 260, 240, "n"), T("L'ACHETEUR|À L'ÉTRANGER", "l'étranger", 560, 92), K("UN TRANSPORTEUR + DES FRAIS À AVANCER", "transporteur", 1040, 50), ST("TOUJOURS NON", "non", 1170)],
      sfx=[N("trois"), ("impact-bass-2", "non", 1, -.1, .22)]),
 dict(id="05-regle", name="La règle", window=(34, 39), chunks=["La règle est *simple*~:", "l'argent est *vérifié*,", "ensuite les *clés*.", "Jamais l'*inverse*."],
      shots=[("paiement", None, 4), ("remise-cles", "clés", 0)],
      items=[T("LA RÈGLE", None), B("ARGENT VÉRIFIÉ", "vérifié", 760, 110), K("ENSUITE LES CLÉS", "clés", 940, 64), ST("JAMAIS L'INVERSE", "l'inverse", 1170)],
      sfx=[("impact-bass-1", "vérifié", 1, -.1, .2)]),
] + tail(6)
