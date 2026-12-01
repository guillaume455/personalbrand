exec(open("forge/specs/_tail.py").read())
IMAGES = [C + f for f in ["parc1.jpg", "parc2.jpg", "parc3.jpg", "parc4.jpg", "golf.jpg", "x4.jpg", "fiat.jpg"]] + [J + "jag-01.jpg", J + "jag-32.jpg", PM + "ph-moteur22.jpg", PO + "20140606_174128.jpg"]
SPOKEN_SYL = {"15000": 3, "12000": 3, "5000": 2}
SCENES = [
 dict(id="01-hook", name="Hook", window=(0, 5), sfx=HOOK, chunks=["Tu veux vendre", "des voitures.", "D'accord.", "Mais tu veux porter", "le stock,", "ou pas~?", "Parce que ce sont", "deux métiers différents."],
      shots=[('aerien-rangees', None, 0), ('cles-poignee', "d'accord", 0), ('bache', 'stock', 0), ('showroom', 'parce', 0)],
      items=[T("PORTER LE STOCK|OU PAS ?", None, 330, 112), T("DEUX MÉTIERS|DIFFÉRENTS", "parce", 330, 112)]),
 dict(id="02-voiture", name="La même voiture", window=(5, 9), chunks=["Prenons la même *voiture*,", "*15~000* euros,", "vendue au même client."],
      shots=[('voiture-grise', None, '50% 50%'), ('remise-cles', 'vendue', 0)],
      items=[T("LA MÊME VOITURE", "prenons"), B("15 000 €", "15000"), K("VENDUE AU MÊME CLIENT", "vendue")]),
 dict(id="03-acheter", name="Acheter pour revendre", window=(9, 24), chunks=["Le premier l'achète", "*12~000* euros,", "avec son *argent*.", "Il la *stocke*.", "Et pendant qu'elle dort,", "elle *coûte*~:", "les frais", "sur l'argent immobilisé,", "la place, le parc.", "Et tout le *risque*", "est pour lui~:", "la garantie légale,", "les vices cachés,", "et la voiture", "qui peut rester des mois", "sans se vendre."],
      shots=[('paiement', None, 0), ('bache', 'stocke', 4), ('parking-sombre', 'dort', '50% 50%'), ('silhouette-garage', 'frais', '50% 50%'), ('aerien-parking', 'place', 3), ('pont', 'risque', '50% 50%'), ('diagnostic', 'garantie', 0), ('fumee', 'vices', 0), ('jours', 'mois', 0)],
      items=[T("ACHETER|POUR REVENDRE", "premier"), B("12 000 €", "12000"), K("DE SON ARGENT", "argent"), T("IL LA STOCKE", "stocke"),
             K("FRAIS · PLACE · PARC", "frais"), ST("TOUT LE RISQUE : POUR LUI", "risque", 820), K("GARANTIE LÉGALE · VICES CACHÉS", "garantie"), K("DES MOIS SANS SE VENDRE", "mois")],
      sfx=[("impact-bass-2", "risque", 1, -.1, .26)]),
 dict(id="04-sans-acheter", name="Vendre sans acheter", window=(24, 35), chunks=["Le second", "n'achète *rien*.", "Le propriétaire", "lui confie la *vente*.", "Il *estime* la voiture,", "il fait l'*annonce*,", "il trouve le *client*.", "La voiture reste", "au *propriétaire*", "jusqu'à la vente."],
      shots=[('prend-cles', None, 0), ('signature', 'propriétaire', 0), ('epaisseur', 'estime', 0), ('photo-tel', "l'annonce", 0), ('achat-concession', 'client', 0), ('cle-console', 'reste', '50% 50%')],
      items=[T("VENDRE|SANS ACHETER", "second"), B("0 €", "rien", 820, 230), K("IL ESTIME", "estime"), K("IL FAIT L'ANNONCE", "l'annonce"), K("IL TROUVE LE CLIENT", "client"), K("LA VOITURE RESTE AU PROPRIÉTAIRE", "reste")]),
 dict(id="05-face", name="Face à face", window=(35, 41), chunks=["D'un côté,", "*12~000* euros immobilisés", "et tous les *risques*.", "De l'autre,", "*zéro* euro", "dans la voiture."],
      shots=[('sablier', None, 0), ('cadenas', 'risques', '50% 50%'), ('cle-main', "l'autre", 0)],
      items=[B("12 000 €", "12000", 540, 150, "b1"), K("IMMOBILISÉS + TOUS LES RISQUES", "immobilisés", 710, 52, "k1"), B("0 €", "zéro", 880, 170, "b2"), K("DANS LA VOITURE", "voiture", 1060, 52, "k2")],
      sfx=[("whoosh-cinematic", None, 0, 0.0, .2)]),
 dict(id="06-avantage", name="L'avantage", window=(41, 54), chunks=["Avec *5~000* euros", "en poche,", "tu ne peux pas", "acheter de *stock*.", "Mais tu peux déjà", "vendre des voitures", "*sans* les acheter.", "Certains passent au stock", "plus tard.", "Beaucoup choisissent", "de ne jamais le faire.", "Parce que ne pas avoir", "de stock,", "ce n'est pas une *étape*.", "C'est un *avantage*."],
      shots=[('calc-docs', None, '50% 50%'), ('etiquette', 'stock', '50% 50%'), ('cles-poignee', 'mais', 4), ('route-nuit', 'certains', 0), ('parc-marche', 'beaucoup', 0), ('phares-reveal', 'parce', 2), ('jante', 'avantage', 0)],
      items=[B("5 000 €", "5000"), ST("PAS DE STOCK", "stock"), T("VENDRE|SANS ACHETER", "mais"), K("CERTAINS PASSENT AU STOCK", "certains", 1180), K("BEAUCOUP N'Y PASSENT JAMAIS", "beaucoup", 1180), T("PAS UNE ÉTAPE", "étape"), T("UN AVANTAGE", "avantage")]),
] + tail(7)
