#!/usr/bin/env python3
"""Reel « la Lotus Elise orange » (FORGE) : une seule photo de la Lotus (2009), découpée en plans verticaux différents
pour ne jamais montrer deux fois le même cadre, plus le détourage posé sur crème et trois photos de Guillaume.
Sources hors dépôt (banque/ est ignoré) : banque/lotus (photo + détourage du Drive), banque/histoire (photos de Guillaume).
Écrit banque/forge/lo-<clé>.jpg en 1080x1920, en couleur. La plaque de la Citroën garée derrière est floutée.
Usage : python3 forge/make_lotus.py   (depuis la racine du dépôt)"""
import subprocess
L, H, OUT = "banque/lotus/lotuse elise guillaume.jpg", "banque/histoire", "banque/forge"
PLATE = [(1612, 230, 72, 34)]
P = {  # clé: (source, cx, cy, zoom)
    "large": (L, .56, .5, 1.0),        # Guillaume au volant, plan d'ouverture
    "retro": (L, .55, .58, 1.55),      # portière et rétroviseur
    "pluie": (L, .27, .42, 1.7),       # gouttes sur le pare-brise
    "roue": (L, .86, .66, 1.45),       # roue et aile arrière
    "aile": (L, .3, .74, 1.6),         # aile avant, clignotant
    "visage": (L, .565, .42, 2.1),     # visage derrière la vitre
    "casquette": (f"{H}/casquette.png", .44, .5, 1.0),
    "bureau": (f"{H}/bureau-jeune.jpg", .38, .5, 1.0),
    "couloir": (f"{H}/couloir.jpg", .5, .5, 1.0),
}


def run(*a):
    subprocess.run(list(a), check=True)


def size(f):
    w, h = subprocess.run(["identify", "-format", "%w %h", f + "[0]"], capture_output=True, text=True, check=True).stdout.split()
    return int(w), int(h)


def crop(src, out, cx, cy, zoom):
    tmp = "/tmp/lo-src.png"
    cmd = ["convert", src, "-background", "#0A0A0A", "-flatten"]
    if src == L:
        for x, y, w, h in PLATE:
            cmd += ["(", "+clone", "-crop", f"{w}x{h}+{x}+{y}", "-scale", "8%", "-scale", "1250%", "-blur", "0x4", ")", "-geometry", f"+{x}+{y}", "-composite"]
    run(*cmd, tmp)
    W, Hh = size(tmp)
    ch = Hh / zoom; cw = ch * 1080 / 1920
    if cw > W:
        cw = W; ch = cw * 1920 / 1080
    x = min(max(0, cx * W - cw / 2), W - cw); y = min(max(0, cy * Hh - ch / 2), Hh - ch)
    run("convert", tmp, "-crop", f"{int(cw)}x{int(ch)}+{int(x)}+{int(y)}", "+repage", "-resize", "1080x1920!",
        "-modulate", "100,108", "-unsharp", "0x1+0.6+0.02", "-quality", "92", out)


for k, (src, cx, cy, z) in P.items():
    crop(src, f"{OUT}/lo-{k}.jpg", cx, cy, z)
    print(f"{OUT}/lo-{k}.jpg")
# la Lotus détourée sur crème, halo bronze, ombre au sol ; le haut reste libre pour le titre
bg, car = "/tmp/lo-bg.png", "/tmp/lo-car.png"
run("convert", "-size", "1080x1920", "radial-gradient:#FFFFFF-#E9E0D2", "(", "-size", "1080x1920", "radial-gradient:rgba(139,115,85,0.38)-rgba(139,115,85,0)",
    ")", "-composite", bg)
run("convert", "banque/lotus/lotus detoure.png", "-trim", "+repage", "-resize", "1420x", "-modulate", "100,106", car)
run("convert", bg, "(", car, "-background", "black", "-shadow", "55x26+0+40", ")", "-geometry", "-300+740", "-composite",
    car, "-geometry", "-300+700", "-composite", "-quality", "92", f"{OUT}/lo-cut.jpg")
print(f"{OUT}/lo-cut.jpg")
# la petite Lotus détourée du schéma (png transparent)
run("convert", "banque/lotus/lotus detoure.png", "-trim", "+repage", "-resize", "300x", "-modulate", "100,106", f"{OUT}/lo-mini.png")
print(f"{OUT}/lo-mini.png")
# 2e photo de la Lotus (de face, entière) : plaque floutée ; « avant » = voiture entière en largeur sur la même photo floutée,
# « phare » = gros plan sur le phare et l'aile avant
F = "banque/lotus/lotus-face.jpg"
FP = "/tmp/lo-face.png"
run("convert", F, "(", "+clone", "-crop", "230x110+298+742", "-scale", "6%", "-scale", "1667%", "-blur", "0x5", ")", "-geometry", "+298+742", "-composite", FP)
W, Hh = size(FP)
run("convert", FP, "-resize", "1080x1920^", "-gravity", "center", "-extent", "1080x1920", "-blur", "0x28", "-modulate", "70,110", "/tmp/lo-bgf.png")
run("convert", FP, "-crop", "1180x660+200+240", "+repage", "-resize", "1160x", "-modulate", "102,112", "/tmp/lo-fg.png")
run("convert", "/tmp/lo-bgf.png", "/tmp/lo-fg.png", "-gravity", "center", "-geometry", "+0+130", "-composite", "-quality", "92", f"{OUT}/lo-avant.jpg")
print(f"{OUT}/lo-avant.jpg")
crop(FP, f"{OUT}/lo-phare.jpg", .47, .55, 1.9)
print(f"{OUT}/lo-phare.jpg")
