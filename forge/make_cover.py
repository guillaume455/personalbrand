#!/usr/bin/env python3
"""FORGE cover for a series reel: darkened photo, cream title, bronze rule, subtitle, logo.
Usage: python3 forge/make_cover.py  (all reels of COVERS)"""
import os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "charte/forge/fonts")
LOGO = os.path.join(ROOT, "vendre-sans-acheter-forge/cover/forge-entete-fond-sombre.svg")
C, PM, PO = "cycles/assets/img/", "pire-marge/assets/img/", "porsche997/assets/img/"
COVERS = {  # project: (title lines, key word underlined in bronze, subtitle, photo, photo position)
    "stock": (["PORTER", "LE STOCK", "OU PAS ?"], "STOCK", "DEUX MÉTIERS DIFFÉRENTS", "banque/covers/bache.jpg", "50% 50%"),
    "telephone": (["LE TÉLÉPHONE", "NE SUFFIT", "PLUS"], "TÉLÉPHONE", "3 CANAUX QUI T'APPARTIENNENT", "banque/covers/tel-bureau.jpg", "50% 50%"),
    "reprise": (["L'ACHETEUR", "AVEC UNE", "REPRISE"], "REPRISE", "MÊME CLIENT, DEUX VENTES", "banque/covers/remise-cles.jpg", "50% 50%"),
    "rotation": (["SPORTIVE", "OU SUV", "+ CITADINE ?"], "SPORTIVE", "LA ROTATION DÉCIDE", "banque/covers/jante.jpg", "50% 50%"),
    "garantie": (["EXTENSION", "DE GARANTIE :", "ARNAQUE ?"], "ARNAQUE", "LIS CES 4 LIGNES", "banque/forge/turbo.jpg", "50% 50%"),
    "porsche": (["MAUVAISE", "ANNONCE,", "BONNE VOITURE"], "BONNE", "MA PREMIÈRE PORSCHE", PO + "20140606_174128.jpg", "50% 50%"),
    "f2-papiers": (["LES 5 PAPIERS", "D'UNE VENTE"], "PAPIERS", "SINON, ELLE SE RETOURNE CONTRE TOI", "banque/covers/tampon.jpg", "50% 50%"),
    "f2-prix": (["0 APPEL ?", "C'EST", "TON PRIX"], "PRIX", "LE BON PRIX EN 3 ÉTAPES", "banque/forge/etiquette.jpg", "50% 50%"),
    "f2-negocier": (["NÉGOCIER", "UN ACHAT"], "NÉGOCIER", "NE PARLE PAS DU PRIX EN PREMIER", "banque/covers/cles-poignee.jpg", "50% 50%"),
    "f2-essai": (["6 POINTS", "AVANT", "D'ACHETER"], "6 POINTS", "15 MINUTES QUI T'ÉVITENT LE PIRE", "banque/covers/dessous.jpg", "50% 50%"),
    "f2-frais": (["LES FRAIS", "QUE TU", "OUBLIES"], "OUBLIES", "AVANT D'ACHETER, FAIS LA LISTE", "banque/covers/calculatrice.jpg", "50% 50%"),
    "f2-trouver": (["TROUVER", "SES PREMIÈRES", "VOITURES"], "TROUVER", "4 ENDROITS, AVANT TOUT LE MONDE", "banque/covers/parc-marche.jpg", "50% 50%"),
    "f2-arnaques": (["3 ARNAQUES", "AU VENDEUR"], "ARNAQUES", "L'ARGENT D'ABORD, LES CLÉS ENSUITE", "banque/forge/cle-console.jpg", "50% 50%"),
    "f3-xbow": (["NI TOIT,", "NI PARE-BRISE,", "NI PORTIÈRES"], "PORTIÈRES", "ET UNE DE MES PLUS BELLES OPÉRATIONS", "banque/forge/xb-w06.jpg", "45% 50%"),
    "f3-ranger": (["4 500 €", "EN 5 JOURS"], "5 JOURS", "SANS JAMAIS L'AVOIR EN STOCK", "banque/covers/train-autos.jpg", "50% 50%"),
    "f4-vendeur": (["NE JAMAIS", "ÉCRIRE ÇA", "À UN VENDEUR"], "VENDEUR", "LES 3 ERREURS QUI TUENT L'APPEL", "banque/forge/tel-noir.jpg", "50% 50%"),
    "f5-questions": (["3 QUESTIONS", "AVANT DE VENDRE", "LA VOITURE", "D'UN AUTRE"], "AUTRE", "LA DERNIÈRE CHANGE TOUT", "banque/forge/deux-cles.jpg", "50% 50%"),
    "f6-moteurs": (["3 MOTEURS", "AVEC LESQUELS", "JE NE PRENDS", "AUCUN RISQUE"], "RISQUE", "TU EN AS DÉJÀ EU UN ?", "banque/covers/pt308-cc0.jpg", "40% 50%"),
    "f7-histoire": (["21 ANS,", "3 000 €", "ET ZÉRO STOCK"], "STOCK", "16 ANS APRÈS : +100 AGENCES", "banque/covers/histoire-casquette.jpg", "50% 50%", "grayscale(.25) brightness(.82) contrast(1.05)"),
    "f8-verites": (["40 HEURES", "DE TRAVAIL,", "0 € GAGNÉ"], "0 €", "3 VÉRITÉS QU'ON NE TE DIT PAS", "banque/covers/verites-fauteuil.jpg", "55% 50%", "grayscale(.1) brightness(.8) contrast(1.05) saturate(1.1)"),
    "f9-elvis": (["12 MÈTRES", "DE LONG"], "12 MÈTRES", "VENDUE À UN MUSÉE AMÉRICAIN", "banque/forge/el-capot1.jpg", "50% 50%",
                 "saturate(1.05) brightness(.8) contrast(1.05)"),
    "chiffres": (["LE MARCHÉ", "DE L'OCCASION", "EN 5 CHIFFRES"], "CHIFFRES", "SOURCES 2025", "banque/covers/aerien-parking.jpg", "50% 50%"),
}
CHROME = "/opt/pw-browsers/chromium_headless_shell"
HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: "T"; src: url("FUJECKA-ExtraBold.ttf"); }} @font-face {{ font-family: "U"; src: url("FUJECKA-Bold.ttf"); }}
html,body{{margin:0;background:#0A0A0A}} #c{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0A0A0A}}
#p{{position:absolute;inset:0;background:url("{img}") {pos}/cover no-repeat;filter:{flt}}}
#g{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,10,.55) 0%,rgba(10,10,10,.25) 30%,rgba(10,10,10,.35) 55%,rgba(10,10,10,.92) 82%,#0A0A0A 100%)}}
#t{{position:absolute;left:0;top:520px;width:1080px;text-align:center;color:#F8F6F3;font:{size}px/1.05 "T";text-shadow:0 6px 30px rgba(0,0,0,.6)}}
#k{{position:relative;display:inline-block}} #k i{{position:absolute;left:-3%;right:-3%;bottom:-.06em;height:.09em;background:#8B7355;border-radius:99px}}
#rule{{position:absolute;left:240px;top:1170px;width:600px;height:6px;background:#8B7355}}
#s{{position:absolute;left:0;top:1215px;width:1080px;text-align:center;color:#F8F6F3;font:56px/1.1 "U";letter-spacing:.04em;text-shadow:0 4px 20px rgba(0,0,0,.7)}}
.logo{{position:absolute;left:390px;top:1700px;width:300px}}
</style></head><body><div id="c"><div id="p"></div><div id="g"></div>
<div id="t">{title}</div><div id="rule"></div><div id="s">{sub}</div>
<img class="logo" src="forge-entete-fond-sombre.svg"></div></body></html>"""

for name, (lines, key, sub, img, pos, *flt) in COVERS.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]:
        continue
    d = os.path.join(ROOT, name if "-" in name else f"f-{name}", "cover")
    os.makedirs(d, exist_ok=True)
    for f in ("FUJECKA-ExtraBold.ttf", "FUJECKA-Bold.ttf"):
        shutil.copy(os.path.join(FONTS, f), d)
    shutil.copy(LOGO, d)
    shutil.copy(os.path.join(ROOT, img), os.path.join(d, "photo.jpg"))
    html_lines = [l.replace(key, f'<span id="k">{key}<i></i></span>', 1) for l in lines]
    size = 128 if max(len(l) for l in lines) <= 11 else 112
    open(os.path.join(d, "cover.html"), "w").write(HTML.format(img="photo.jpg", pos=pos, size=size, title="<br>".join(html_lines), sub=sub, flt=flt[0] if flt else "grayscale(.85) brightness(.55) contrast(1.05)"))
    out = os.path.join(d, f"cover-{name}-forge.png")
    subprocess.run([CHROME, "--no-sandbox", "--allow-file-access-from-files", "--hide-scrollbars", "--window-size=1080,1920",
                    "--virtual-time-budget=3000", f"--screenshot={out}", "file://" + os.path.join(d, "cover.html")],
                   check=True, capture_output=True)
    jpg = out[:-4] + ".jpg"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-q:v", "2", jpg], check=True)
    os.remove(out)
    print(jpg)
