exec(open("forge/specs/_tail.py").read())
IMAGES = [C + f for f in ["parc1.jpg", "parc2.jpg", "parc3.jpg", "parc4.jpg", "golf.jpg", "x4.jpg", "fiat.jpg", "mustang.jpg", "mini.jpg"]] + [PM + "moteur.jpg"]
SPOKEN_SYL = {"30000": 3, "20000": 2, "10000": 2}
SCENES = [
 dict(id="01-hook", name="Hook", window=(0, 5), sfx=HOOK, chunks=["Tu as 30~000 euros", "et douze mois", "devant toi.", "Deux façons", "de les placer."],
      shots=[("parc4.jpg", None, "50% 50%"), ("mustang.jpg", "douze", "45% 50%"), ("parc2.jpg", "deux", "35% 50%")],
      items=[B("30 000 €", None, 600, 190), K("12 MOIS", "douze", 820, 70), T("DEUX FAÇONS|DE LES PLACER", "deux", 330, 100)]),
 dict(id="02-sportive", name="La sportive", window=(5, 12), chunks=["Option un~:", "une *sportive*", "à 30~000.", "Elle met *quatre* mois", "à se vendre.", "*Trois* ventes", "dans l'année."],
      shots=[("mustang.jpg", None, "45% 50%"), ("mustang.jpg", "quatre", "65% 50%"), ("parc2.jpg", "trois", "35% 50%")],
      items=[T("OPTION 1 :|UNE SPORTIVE", "option"), B("4 MOIS", "quatre"), K("POUR SE VENDRE", "vendre"), B("3 VENTES / AN", "trois", 820, 140)]),
 dict(id="03-suv", name="SUV et citadine", window=(12, 22), chunks=["Option deux~:", "un *SUV* à 20~000", "et une *citadine*", "à 10~000.", "Le SUV part", "en un mois,", "la citadine", "en quinze jours.", "*Trente-six* ventes", "dans l'année."],
      shots=[("x4.jpg", None, "55% 50%"), ("mini.jpg", "citadine", "50% 50%"), ("x4.jpg", ("suv", 2), "40% 50%"), ("mini.jpg", ("citadine", 2), "60% 50%"), ("parc1.jpg", "trente-six", "30% 50%")],
      items=[T("OPTION 2 :|SUV + CITADINE", "option"), B("1 MOIS", ("suv", 2)), B("15 JOURS", "quinze"), B("36 VENTES / AN", "trente-six", 820, 140)]),
 dict(id="04-budget", name="Même budget", window=(22, 26), chunks=["Même *budget*", "de départ.", "*Douze* fois", "plus de ventes."],
      shots=[("parc3.jpg", None, "60% 50%"), ("parc4.jpg", "douze", "50% 50%")],
      items=[T("MÊME BUDGET", "même"), B("12 FOIS", "douze", 760, 200), K("PLUS DE VENTES", "ventes")]),
 dict(id="05-rotation", name="La rotation", window=(26, 38), chunks=["La voiture qui fait", "la plus belle *marge*", "sur le papier,", "c'est souvent celle", "qui fait tourner", "ton argent", "le moins *vite*.", "Ce qui compte,", "ce n'est pas la marge", "d'une vente.", "C'est combien de fois", "ton argent *revient*", "dans l'année."],
      shots=[("mustang.jpg", None, "45% 50%"), ("parc2.jpg", "souvent", "35% 50%"), ("golf.jpg", "compte", "45% 50%"), ("fiat.jpg", "combien", "50% 50%")],
      items=[T("LA PLUS BELLE MARGE", "marge"), K("TOURNE SOUVENT LE MOINS VITE", "souvent"), T("CE QUI COMPTE", "compte"), T("COMBIEN DE FOIS|TON ARGENT REVIENT", "combien", 330, 96)]),
 dict(id="06-risque", name="Le risque", window=(38, 45), chunks=["Et il y a le *risque*.", "Une panne sur une sportive", "se paie au prix", "d'une sportive.", "Sur une citadine,", "c'est *cinq* fois moins."],
      shots=[("moteur.jpg", None, "55% 50%"), ("mini.jpg", "citadine", "50% 50%")],
      items=[ST("LE RISQUE", "risque", 600), K("UNE PANNE AU PRIX D'UNE SPORTIVE", "panne"), B("5 FOIS MOINS", "cinq", 820, 150)],
      sfx=[("impact-bass-2", "risque", 1, -.1, .26)]),
 dict(id="07-regle", name="La règle", window=(45, 56), chunks=["Au début,", "prends les voitures", "qui tournent *vite*", "et qui cassent", "pas *cher*.", "Et si tu vends", "*sans* acheter,", "tu n'immobilises même pas", "ces 30~000 euros.", "Ce qui compte,", "c'est le nombre", "de voitures que tu *vends*."],
      shots=[("fiat.jpg", None, "50% 50%"), ("golf.jpg", "cassent", "45% 50%"), ("parc1.jpg", "si", "30% 50%"), ("x4.jpg", "compte", "55% 50%")],
      items=[T("QUI TOURNENT VITE", "vite"), T("ET CASSENT PAS CHER", "cassent"), T("VENDRE|SANS ACHETER", "sans"), B("0 € IMMOBILISÉ", "n'immobilises", 920, 130), T("LE NOMBRE DE|VOITURES VENDUES", "nombre", 330, 100)]),
] + tail(8)
