exec(open("forge/specs/_tail.py").read())
IMAGES = [C + f for f in ["parc1.jpg", "parc2.jpg", "parc3.jpg", "parc4.jpg", "golf.jpg", "x4.jpg", "fiat.jpg", "mustang.jpg", "mini.jpg"]]
SPOKEN_SYL = {"55millions": 6, "47": 6, "11ans": 3, "15ans": 3, "20200euros": 7, "4": 4, "147jours": 6, "30jours": 3}
SCENES = [
 dict(id="01-hook", name="Hook", window=(0, 5), sfx=HOOK, chunks=["Cinq chiffres", "sur le marché", "de l'occasion", "en France.", "Si tu veux vendre", "des voitures,", "tu dois les connaître."],
      shots=[("parc4.jpg", None, "50% 50%"), ("parc3.jpg", "si", "60% 50%")],
      items=[T("LE MARCHÉ DE|L'OCCASION|EN 5 CHIFFRES", None, 330, 104), K("À CONNAÎTRE POUR VENDRE", "connaître", 1040)]),
 dict(id="02-volume", name="Le volume", window=(5, 13), chunks=["Un~:", "*5,5~millions*", "de voitures d'occasion", "vendues l'an dernier.", "Plus de *trois* occasions", "pour une neuve.", "Le marché est là,", "et il est *énorme*."],
      shots=[("parc1.jpg", None, "30% 50%"), ("parc2.jpg", "plus", "35% 50%"), ("parc3.jpg", "marché", "60% 50%")],
      items=[B("1", "un", 260, 240, "n"), B("5,5 MILLIONS", "55millions", 760, 140), K("VENTES PAR AN", "vendues", 920, 56), SRC("SOURCE · SDES, 2025", "vendues", 1000), B("3 POUR 1 NEUVE", "trois", 760, 120), T("UN MARCHÉ ÉNORME", "énorme", 560)],
      sfx=[("impact-bass-1", "un", 1, -.1, .2)]),
 dict(id="03-particuliers", name="Entre particuliers", window=(13, 22), chunks=["Deux~:", "*47~%*", "des ventes se font", "entre *particuliers*.", "Près d'une voiture sur deux", "se vend sans passer", "par un professionnel.", "C'est un marché", "à *prendre*."],
      shots=[("golf.jpg", None, "45% 50%"), ("fiat.jpg", "près", "50% 50%"), ("x4.jpg", "marché", "55% 50%")],
      items=[B("2", "deux", 260, 240, "n"), B("47 %", "47", 760, 200), K("ENTRE PARTICULIERS", "particuliers", 960), SRC("SOURCE · NGC-DATA, 2025", "particuliers", 1040), T("UN MARCHÉ À PRENDRE", "marché", 1120, 72)],
      sfx=[("impact-bass-1", "deux", 1, -.1, .2)]),
 dict(id="04-age", name="L'âge moyen", window=(22, 30), chunks=["Trois~:", "*11~ans*", "d'âge moyen.", "Près d'une voiture vendue", "sur trois", "a plus de 15~ans.", "Le vrai volume", "est sur les voitures", "*abordables*."],
      shots=[("fiat.jpg", None, "50% 50%"), ("mini.jpg", "près", "50% 50%"), ("golf.jpg", "volume", "45% 50%")],
      items=[B("3", "trois", 260, 240, "n"), B("11 ANS", "11ans", 760, 200), K("D'ÂGE MOYEN", "d'âge", 960), SRC("SOURCE · SDES, 2025", "d'âge", 1040), K("1 SUR 3 A PLUS DE 15 ANS", "15ans", 960), T("LE VOLUME :|LES VOITURES ABORDABLES", "volume", 1110, 60)],
      sfx=[("impact-bass-1", "trois", 1, -.1, .2)]),
 dict(id="05-prix", name="Le prix moyen", window=(30, 37), chunks=["Quatre~:", "*20~200~euros*", "de prix moyen,", "en *baisse*", "de près de 4~%", "sur un an.", "Les prix *descendent*."],
      shots=[("x4.jpg", None, "55% 50%"), ("parc3.jpg", "baisse", "60% 50%"), ("parc2.jpg", "descendent", "35% 50%")],
      items=[B("4", "quatre", 260, 240, "n"), B("20 200 €", "20200euros", 760, 200), K("PRIX MOYEN", "prix", 960), SRC("SOURCE · LA CENTRALE, 2025", "prix", 1040), K("- 4 % SUR UN AN", "baisse", 960), T("LES PRIX DESCENDENT", "descendent", 1120, 72)],
      sfx=[("impact-bass-1", "quatre", 1, -.1, .2)]),
 dict(id="06-delai", name="Le délai", window=(37, 49), chunks=["Cinq~:", "*147~jours*.", "C'est le temps moyen", "qu'une voiture reste", "chez un marchand", "avant d'être vendue.", "Cinq *mois*.", "Si tu vends", "en *30~jours*,", "tu es cinq fois", "plus *rapide*", "que le marché."],
      shots=[("parc4.jpg", None, "50% 50%"), ("parc1.jpg", "marchand", "30% 50%"), ("golf.jpg", "si", "45% 50%"), ("x4.jpg", "rapide", "55% 50%")],
      items=[B("5", "cinq", 260, 240, "n"), B("147 JOURS", "147jours", 760, 180), K("CHEZ UN MARCHAND", "marchand", 960), SRC("SOURCE · MOBILIANS / AAA DATA, 2026", "marchand", 1040), K("5 MOIS", "mois", 960), B("30 JOURS", "30jours", 760, 180), T("5 FOIS PLUS RAPIDE", "rapide", 560)],
      sfx=[("impact-bass-1", "cinq", 1, -.1, .2)]),
] + tail(7)
