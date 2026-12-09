"""Photos personnelles -> images verticales 1080x1920 pour le reel « mon histoire » (FORGE).
Les photos restent hors du dépôt (banque/ est ignoré) : python3 forge/make_hist.py banque/histoire
  archive : tirage papier crème légèrement tourné, ton vieilli, sur la même photo floutée et assombrie
  now     : photo en pleine largeur posée à partir de y=440, fond flou au-dessus (place pour le titre)
  cut     : détourage (png transparent) sur fond #0A0A0A avec un halo bronze
Écrit banque/forge/h-<clé>.jpg"""
import subprocess, sys, os
SRC = sys.argv[1]
PICS = {  # clé: (fichier, mode, rotation ou décalage)
    "lotus": ("lotus.jpg", "archive", -2.5), "bureau": ("bureau-jeune.jpg", "archive", 2), "selfie": ("selfie-bmw.jpg", "archive", -1.5),
    "vide": ("bureau2010.jpg", "archive", 1.5), "parking": ("parking.jpg", "archive", -2), "mathieu": ("mathieu.jpg", "archive", 2.5),
    "trophees": ("trophees.jpg", "group", 0), "ibiza": ("ibiza.jpg", "group", 0), "karting": ("karting.jpg", "group", 0),
    "fauteuil": ("fauteuil.png", "now", 0), "casquette": ("casquette.png", "now", 0), "debout": ("debout.png", "now", 0),
    "reunion": ("reunion.jpg", "now", 0), "shenzhen": ("shenzhen.png", "now", 0), "cactus": ("cactus.png", "now", 0),
    "couloir": ("couloir.jpg", "now", 0), "polo": ("polo.png", "cut", 0),
}
def run(*a): subprocess.run(list(a), check=True)
def bg(src, out):
    run("convert", src, "-background", "#0A0A0A", "-flatten", "-resize", "1080x1920^", "-gravity", "center", "-extent", "1080x1920",
        "-blur", "0x30", "-modulate", "45,70", out)
for k, (f, mode, r) in PICS.items():
    if len(sys.argv) > 2 and k not in sys.argv[2:]:
        continue
    src, out, b, fg = os.path.join(SRC, f), f"banque/forge/h-{k}.jpg", f"/tmp/h-{k}-bg.png", f"/tmp/h-{k}-fg.png"
    if mode == "cut":
        run("convert", "-size", "1080x1920", "radial-gradient:rgba(139,115,85,0.55)-#0A0A0A", "-background", "#0A0A0A", "-flatten", b)
        run("convert", src, "-resize", "1080x", fg)
        h = int(subprocess.check_output(["identify", "-format", "%h", fg]))
        run("convert", b, fg, "-gravity", "NorthWest", "-geometry", f"+0+{1920 - h}", "-composite", "-quality", "92", out)
    elif mode == "now":
        bg(src, b)
        run("convert", src, "-resize", "1080x", fg)
        h = int(subprocess.check_output(["identify", "-format", "%h", fg]))
        top = max(1920 - h, 440) if h < 1480 else 440
        run("convert", b, "(", fg, "-alpha", "set", "-channel", "A", "-fx", f"j<60 ? a*j/60 : a", "+channel", ")",
            "-gravity", "NorthWest", "-geometry", f"+0+{top}", "-composite", "-quality", "92", out)
    else:
        bg(src, b)
        w = 940 if mode == "archive" else 1560
        tone = ["-modulate", "104,40", "-fill", "#B89668", "-colorize", "14%", "-level", "6%,96%", "-attenuate", "0.25", "+noise", "Gaussian"] if mode == "archive" else []
        run("convert", src, "-resize", f"{w - 44}x660" if mode == "archive" else f"{w - 44}x", *tone, *([] if mode == "archive" else ["-gravity", "center", "-crop", "1080x+0+0", "+repage"]), fg)
        if mode == "archive":
            run("convert", fg, "-bordercolor", "#F3EEE4", "-border", "22", "-background", "none", "-rotate", str(r),
                "(", "+clone", "-background", "black", "-shadow", "60x14+0+18", ")", "+swap", "-background", "none", "-layers", "merge", "+repage", fg)
        h = int(subprocess.check_output(["identify", "-format", "%h", fg])); w2 = int(subprocess.check_output(["identify", "-format", "%w", fg]))
        run("convert", b, fg, "-gravity", "NorthWest", "-geometry", f"+{(1080 - w2) // 2}+{(920 if mode == 'archive' else 880) - h // 2}", "-composite", "-quality", "92", out)
    for t in (b, fg):
        if os.path.exists(t): os.remove(t)
    print(out)
