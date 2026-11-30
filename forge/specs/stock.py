exec(open("forge/specs/_tail.py").read())
IMAGES = [C + f for f in ["parc1.jpg", "parc2.jpg", "parc3.jpg", "parc4.jpg", "golf.jpg", "x4.jpg", "fiat.jpg"]] + [J + "jag-01.jpg", J + "jag-32.jpg", PM + "ph-moteur22.jpg", PO + "20140606_174128.jpg"]
SPOKEN_SYL = {"15000": 3, "12000": 3, "5000": 2}
SCENES = [
 dict(id="01-hook", name="Hook", window=(0, 5), sfx=HOOK, chunks=["Tu veux vendre", "des voitures.", "D'accord.", "Mais tu veux porter", "le stock,", "ou pas~?", "Parce que ce sont", "deux métiers différents."],
      shots=[("parc4.jpg", None, "50% 50%"), ("golf.jpg", "mais", "45% 50%"), ("parc1.jpg", "parce", "30% 50%")],
      items=[T("PORTER LE STOCK|OU PAS ?", None, 330, 112), T("DEUX MÉTIERS|DIFFÉRENTS", "parce", 330, 112)]),
 dict(id="02-voiture", name="La même voiture", window=(5, 9), chunks=["Prenons la même *voiture*,", "*15~000* euros,", "vendue au même client."],
      shots=[("golf.jpg", None, "45% 50%"), ("golf.jpg", "vendue", "60% 50%")],
      items=[T("LA MÊME VOITURE", "prenons"), B("15 000 €", "15000"), K("VENDUE AU MÊME CLIENT", "vendue")]),
 dict(id="03-acheter", name="Acheter pour revendre", window=(9, 24), chunks=["Le premier l'achète", "*12~000* euros,", "avec son *argent*.", "Il la *stocke*.", "Et pendant qu'elle dort,", "elle *coûte*~:", "les frais", "sur l'argent immobilisé,", "la place, le parc.", "Et tout le *risque*", "est pour lui~:", "la garantie légale,", "les vices cachés,", "et la voiture", "qui peut rester des mois", "sans se vendre."],
      shots=[("parc3.jpg", None, "60% 50%"), ("parc2.jpg", "stocke", "35% 50%"), ("parc4.jpg", "frais", "50% 50%"), ("ph-moteur22.jpg", "risque", "50% 50%"), ("parc1.jpg", "mois", "30% 50%")],
      items=[T("ACHETER|POUR REVENDRE", "premier"), B("12 000 €", "12000"), K("DE SON ARGENT", "argent"), T("IL LA STOCKE", "stocke"),
             K("FRAIS · PLACE · PARC", "frais"), ST("TOUT LE RISQUE : POUR LUI", "risque", 820), K("GARANTIE LÉGALE · VICES CACHÉS", "garantie"), K("DES MOIS SANS SE VENDRE", "mois")],
      sfx=[("impact-bass-2", "risque", 1, -.1, .26)]),
 dict(id="04-sans-acheter", name="Vendre sans acheter", window=(24, 35), chunks=["Le second", "n'achète *rien*.", "Le propriétaire", "lui confie la *vente*.", "Il *estime* la voiture,", "il fait l'*annonce*,", "il trouve le *client*.", "La voiture reste", "au *propriétaire*", "jusqu'à la vente."],
      shots=[("x4.jpg", None, "55% 50%"), ("fiat.jpg", "propriétaire", "50% 50%"), ("parc3.jpg", "estime", "60% 50%"), ("golf.jpg", "l'annonce", "45% 50%"), ("20140606_174128.jpg", "client", "50% 50%"), ("x4.jpg", "reste", "40% 50%")],
      items=[T("VENDRE|SANS ACHETER", "second"), B("0 €", "rien", 820, 230), K("IL ESTIME", "estime"), K("IL FAIT L'ANNONCE", "l'annonce"), K("IL TROUVE LE CLIENT", "client"), K("LA VOITURE RESTE AU PROPRIÉTAIRE", "reste")]),
 dict(id="05-face", name="Face à face", window=(35, 41), chunks=["D'un côté,", "*12~000* euros immobilisés", "et tous les *risques*.", "De l'autre,", "*zéro* euro", "dans la voiture."],
      shots=[("parc2.jpg", None, "35% 50%"), ("golf.jpg", "l'autre", "45% 50%")],
      items=[B("12 000 €", "12000", 540, 150, "b1"), K("IMMOBILISÉS + TOUS LES RISQUES", "immobilisés", 710, 52, "k1"), B("0 €", "zéro", 880, 170, "b2"), K("DANS LA VOITURE", "voiture", 1060, 52, "k2")],
      sfx=[("whoosh-cinematic", None, 0, 0.0, .2)]),
 dict(id="06-avantage", name="L'avantage", window=(41, 54), chunks=["Avec *5~000* euros", "en poche,", "tu ne peux pas", "acheter de *stock*.", "Mais tu peux déjà", "vendre des voitures", "*sans* les acheter.", "Certains passent au stock", "plus tard.", "Beaucoup choisissent", "de ne jamais le faire.", "Parce que ne pas avoir", "de stock,", "ce n'est pas une *étape*.", "C'est un *avantage*."],
      shots=[("fiat.jpg", None, "50% 50%"), ("golf.jpg", "mais", "45% 50%"), ("parc3.jpg", "certains", "60% 50%"), ("x4.jpg", "beaucoup", "55% 50%"), ("golf.jpg", "parce", "60% 50%")],
      items=[B("5 000 €", "5000"), ST("PAS DE STOCK", "stock"), T("VENDRE|SANS ACHETER", "mais"), K("CERTAINS PASSENT AU STOCK", "certains", 1180), K("BEAUCOUP N'Y PASSENT JAMAIS", "beaucoup", 1180), T("PAS UNE ÉTAPE", "étape"), T("UN AVANTAGE", "avantage")]),
] + tail(7)
