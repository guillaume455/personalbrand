exec(open("forge/specs/_tail.py").read())
IMAGES = [C + f for f in ["parc1.jpg", "parc2.jpg", "parc3.jpg", "golf.jpg", "x4.jpg", "fiat.jpg", "mustang.jpg", "mini.jpg"]] + [J + "jag-32.jpg", J + "jag-11.jpg"]
SPOKEN_SYL = {"10000": 2}
SCENES = [
 dict(id="01-hook", name="Hook", window=(0, 4), sfx=HOOK, chunks=["Tu vends des voitures~?", "Prenons deux acheteurs.", "Même voiture,", "même prix."],
      shots=[('showroom', None, 0), ('achat-concession', 'prenons', 0), ('voiture-grise', 'même', '50% 50%')],
      items=[T("DEUX ACHETEURS", None, 330, 116), K("MÊME VOITURE, MÊME PRIX", "même", 1040, 60)]),
 dict(id="02-premier", name="Le premier", window=(4, 9), chunks=["Le premier paie", "*10~000* euros comptant,", "sans discuter.", "Le *rêve*."],
      shots=[('paiement', None, 0), ('remise-cles', 'sans', 0), ('cle-main', 'rêve', 0)],
      items=[T("LE PREMIER", "premier"), B("10 000 €", "10000"), K("COMPTANT, SANS DISCUTER", "comptant"), ST("LE RÊVE", "rêve", 1170)]),
 dict(id="03-second", name="Le second", window=(9, 17), chunks=["Le second paie aussi", "*10~000* euros,", "mais il a une voiture", "à *reprendre*.", "La plupart des vendeurs", "choisissent le *premier*.", "*Erreur*."],
      shots=[('hesite', None, 0), ('bache', 'reprendre', 0), ('vendeur-feux', 'plupart', '50% 50%'), ('tampon', 'erreur', 0)],
      items=[T("LE SECOND", "second"), B("10 000 €", "10000"), K("+ UNE VOITURE À REPRENDRE", "reprendre"), ST("ERREUR", "erreur", 1170)],
      sfx=[("impact-bass-2", "erreur", 1, -.1, .26)]),
 dict(id="04-deux-ventes", name="Deux ventes", window=(17, 27), chunks=["Avec le second,", "sa voiture devient", "ta prochaine *vente*.", "Même client,", "*deux* ventes.", "Et aujourd'hui,", "trouver des voitures,", "c'est le plus *dur*.", "La reprise,", "c'est une voiture", "qui vient à *toi*."],
      shots=[('echange-cles', None, 0), ('lavage', 'deux', 0), ('aerien-parking', 'trouver', 0), ('cles-poignee', 'reprise', 2)],
      items=[T("TA PROCHAINE VENTE", "vente"), T("MÊME CLIENT,|DEUX VENTES", "même"), K("TROUVER DES VOITURES : LE PLUS DUR", "trouver"), T("UNE VOITURE|QUI VIENT À TOI", "reprise")]),
 dict(id="05-piege", name="Le piège", window=(27, 36), chunks=["Mais attention au *piège*~:", "surestimer la reprise", "pour signer la vente.", "Une reprise mal estimée", "mange tout", "ce que tu viens de faire.", "Elle s'estime", "comme un *achat*,", "au centime près."],
      shots=[('signature', None, 3), ('dessous', 'mal', 0), ('epaisseur', "s'estime", 3), ('balance', 'centime', '50% 50%')],
      items=[ST("LE PIÈGE", "piège", 600), T("SURESTIMER|LA REPRISE", "surestimer"), K("ELLE MANGE TOUT", "mange"), T("ELLE S'ESTIME|COMME UN ACHAT", "s'estime"), K("AU CENTIME PRÈS", "centime")],
      sfx=[("impact-bass-2", "piège", 1, -.1, .26)]),
 dict(id="06-regle", name="La règle", window=(36, 40), chunks=["Entre deux clients", "au même prix,", "prends celui", "qui a une *reprise*."],
      shots=[('deux-cles', None, '50% 50%'), ('remise-cles', 'prends', 3)],
      items=[T("ENTRE DEUX CLIENTS", "entre"), T("PRENDS CELUI|QUI A UNE REPRISE", "prends")]),
] + tail(7)
