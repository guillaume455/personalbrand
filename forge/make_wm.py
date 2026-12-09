"""Photos libres (Wikimedia Commons, Flickr CC) -> images verticales 1080x1920 pour les reels FORGE.
Fond : la même photo agrandie, floutée et assombrie ; devant : la photo entière en largeur, centrée vers y=880 ;
plaques floutées (boîtes en fractions de l'image source) ; crédit de l'auteur et licence en petit sous la photo.
Usage : python3 forge/make_wm.py <dossier source> ; écrit banque/forge/wm-<clé>.jpg"""
import subprocess, sys, os
SRC = sys.argv[1]
FONT = "vendre-sans-acheter-forge/assets/fonts/charte/FUJECKA-Bold.ttf"
PICS = {  # clé: (fichier, crédit, [boîtes plaque x0,y0,x1,y1])
    "pt208a": ("wm/pt208-0.jpg", "PHOTO M 93 · CC BY-SA 3.0 DE", []),
    "pt208b": ("wm/pt208-2.jpg", "PHOTO JUST A MAN · CC BY 4.0", [(0.08, 0.55, 0.22, 0.66)]),
    "pt308": ("wm/pt308-3.jpg", "PHOTO RUTGER VAN DER MAAR · CC BY 2.0", []),
    "ptc3": ("wm/ptc3-5.jpg", "PHOTO RL GNZLZ · CC BY-SA 2.0", []),
    "e90a": ("ov/e90-2.jpg", "PHOTO NAKHON100 · CC BY 2.0", [(0.79, 0.62, 0.90, 0.71)]),
    "e90b": ("ov/e90-4.jpg", "PHOTO NAKHON100 · CC BY 2.0", [(0.54, 0.555, 0.66, 0.635), (0.0, 0.54, 0.04, 0.6)]),
    "e87": ("ov/e87-7.jpg", "PHOTO NAKHON100 · CC BY 2.0", [(0.75, 0.68, 0.88, 0.78), (0.0, 0.32, 0.05, 0.37)]),
    "golf6": ("wm/golf6-0.jpg", "PHOTO SANTERI VIINAMÄKI · CC BY-SA 4.0", [(0.21, 0.64, 0.29, 0.69)]),
    "fabia": ("ov/tsi-3.jpg", "PHOTO CARDINATOR25 · CC BY 2.0", [(0.84, 0.70, 0.99, 0.80)]),
}
for k, (f, credit, boxes) in PICS.items():
    if len(sys.argv) > 2 and k not in sys.argv[2:]:
        continue
    src = os.path.join(SRC, f)
    w, h = map(int, subprocess.check_output(["identify", "-format", "%w %h", src]).split())
    tmp = f"/tmp/wm-{k}.png"
    cmd = ["convert", src]
    for x0, y0, x1, y1 in boxes:   # floute chaque plaque
        bw, bh, bx, by = int((x1 - x0) * w), int((y1 - y0) * h), int(x0 * w), int(y0 * h)
        cmd += ["(", "-clone", "0", "-crop", f"{bw}x{bh}+{bx}+{by}", "+repage", "-scale", "8%", "-scale", f"{bw}x{bh}!", "-blur", "0x6", ")",
                "-geometry", f"+{bx}+{by}", "-composite"]
    cmd += ["-resize", "1080x", tmp]
    subprocess.run(cmd, check=True)
    fh = int(subprocess.check_output(["identify", "-format", "%h", tmp]))
    top = 880 - fh // 2
    out = f"banque/forge/wm-{k}.jpg"
    subprocess.run(["convert", "(", tmp, "-resize", "1080x1920^", "-gravity", "center", "-extent", "1080x1920", "-blur", "0x28",
                    "-modulate", "55,80", ")", tmp, "-gravity", "NorthWest", "-geometry", f"+0+{top}", "-composite",
                    "-font", FONT, "-pointsize", "24", "-fill", "rgba(248,246,243,0.75)", "-gravity", "NorthEast",
                    "-annotate", f"+24+{top + fh + 10}", credit, "-quality", "92", out], check=True)
    os.remove(tmp)
    print(out)
