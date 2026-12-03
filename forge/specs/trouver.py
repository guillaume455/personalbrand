exec(open("forge/specs/_tail.py").read())
IMAGES = []
SPOKEN_SYL = {}
N = lambda c: ("impact-bass-1", c, 1, -.1, .2)
SCENES = [
 dict(id="01-hook", name="Hook", window=(0, 6), sfx=HOOK, chunks=["Quand tu démarres", "une activité", "de vente automobile,", "le plus *dur*,", "ce n'est pas de vendre.", "C'est de *trouver*", "des voitures à vendre."],
      shots=[("aerien-rangees", None, 0), ("parc-marche", "dur", 0), ("bache", "trouver", 0)],
      items=[T("LE PLUS DUR ?", None, 330, 110), K("CE N'EST PAS DE VENDRE", "vendre", 1040), T("C'EST DE TROUVER|DES VOITURES", "trouver", 330, 100)]),
 dict(id="02-ou", name="Où chercher", window=(6, 9), chunks=["Voici où *chercher*,", "avant tout le *monde*."],
      shots=[("route-nuit", None, 0), ("phares-reveal", "avant", 9)],
      items=[T("OÙ CHERCHER", "chercher"), K("AVANT TOUT LE MONDE", "avant")]),
 dict(id="03-entourage", name="Ton entourage", window=(9, 19), chunks=["*Un*~:", "ton *entourage*.", "Ta famille,", "tes amis,", "tes anciens collègues.", "Dis à tout le monde", "ce que tu fais.", "Chaque personne connaît", "quelqu'un qui veut", "*vendre* sa voiture."],
      shots=[("poignee-mains", None, 0), ("cles-poignee", "famille", 0), ("homme-tel", "dis", 0), ("prend-cles", "chaque", 0)],
      items=[B("1", "un", 260, 240, "n"), T("TON ENTOURAGE", "entourage", 560), K("FAMILLE · AMIS · ANCIENS COLLÈGUES", "famille"), K("DIS À TOUT LE MONDE CE QUE TU FAIS", "dis", 1040, 50), ST("TOUT LE MONDE CONNAÎT UN VENDEUR", "chaque", 1170)],
      sfx=[N("un")]),
 dict(id="04-garages", name="Les garages", window=(19, 27), chunks=["*Deux*~:", "les *garages*.", "Beaucoup refusent", "les reprises,", "et beaucoup n'ont pas", "de force de vente.", "Laisse-leur ton *numéro*,", "et *commissionne-les*."],
      shots=[("aile", None, 0), ("meca-discute", "refusent", 0), ("diagnostic", "force", 4), ("echange-cles", "laisse-leur", 0)],
      items=[B("2", "deux", 260, 240, "n"), T("LES GARAGES", "garages", 560), K("ILS REFUSENT LES REPRISES", "refusent"), K("PAS DE FORCE DE VENTE", "force"), ST("LAISSE TON NUMÉRO", "numéro", 1170)],
      sfx=[N("deux")]),
 dict(id="05-annonces", name="Les annonces qui dorment", window=(27, 36), chunks=["*Trois*~:", "les annonces", "qui ne se *vendent* pas.", "Un vendeur qui attend", "depuis *deux* mois", "est souvent prêt", "à *confier* sa vente", "à quelqu'un", "qui sait faire."],
      shots=[("annonces-tel", None, 0), ("sablier", "attend", 2), ("signature", "confier", 0)],
      items=[B("3", "trois", 260, 240, "n"), T("LES ANNONCES|QUI NE SE VENDENT PAS", "vendent", 560, 84), K("EN LIGNE DEPUIS 2 MOIS", "deux"), ST("PRÊT À CONFIER SA VENTE", "confier", 1170)],
      sfx=[N("trois")]),
 dict(id="06-clients", name="Tes clients", window=(36, 42), chunks=["*Quatre*~:", "tes *clients*.", "Chaque vente réussie,", "c'est une *famille* entière", "qui connaît maintenant", "ton *nom*."],
      shots=[("remise-cles", None, 0), ("cles-poignee", "famille", 4), ("cle-main", "nom", 0)],
      items=[B("4", "quatre", 260, 240, "n"), T("TES CLIENTS", "clients", 560), K("1 VENTE = UNE FAMILLE QUI TE CONNAÎT", "famille", 1040, 50)],
      sfx=[N("quatre")]),
 dict(id="07-regle", name="La règle", window=(42, 48), chunks=["Les meilleures voitures", "ne sont jamais en ligne", "très *longtemps*.", "Elles passent", "par ceux qu'on *connaît*."],
      shots=[("phare-led", None, "50% 50%"), ("echange-cles", "elles", 2)],
      items=[T("LES MEILLEURES VOITURES", "meilleures", 330, 92), K("NE RESTENT PAS EN LIGNE", "longtemps"), T("ELLES PASSENT PAR|CEUX QU'ON CONNAÎT", "elles", 330, 96)],
      sfx=[("impact-bass-2", "connaît", 1, -.1, .2)]),
] + tail(8)
