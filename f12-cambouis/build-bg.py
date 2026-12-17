"""Fonds vidéo du reel « cambouis » (banque/forge, clips verticaux 1080x1920) -> assets/bg/sNN/0001.jpg ...
Une scène = un clip, coupé sur la voix (même découpage que reel.html : début de scène = 1er mot - 0.12 s).
Étalonnage commun : lumineux, légèrement désaturé, ombres chaudes (bronze). Bourbon (scènes 12 à 14, et sa propre voix en scène 13) : extrait d'interview fourni par Guillaume (assets/itw/, hors dépôt), recadré sur lui
(sans les sous-titres ni le logo incrustés) en fenêtre 900x733 à (90, 360), sur fond flouté.
Usage : python3 build-bg.py"""
import json, os, shutil, subprocess
BANK = "../banque/forge"
CLIPS = {0: ("dessous", 0.5), 1: ("sablier", 0.5), 2: ("aerien-rangees", 0.5), 3: ("img", 0), 4: ("img", 0), 5: ("img", 0),
         6: ("img", 0), 7: ("img", 0), 8: ("img", 0), 9: ("img", 0), 10: ("img", 0),
         11: ("itw-portrait", 9.0), 12: ("itw", 24.0), 13: ("itw", None), 14: ("itw", 16.0), 15: ("showroom", 0.5),
         16: ("img", 0), 17: ("etoiles", 0.5), 18: ("img", 0), 19: ("img", 0), 20: ("aerien-parking", 0.5),
         21: ("demarrage", 0.2), 22: ("facade-nuit", 0.5)}
# Photos d'archive (Wikimedia Commons, crédits : CREDITS-PHOTOS.txt, fichiers hors dépôt dans assets/photos/) :
# (fichier, recadrage en fractions x0 y0 x1 y1, haut de l'image à l'écran). Largeur 1080, fond = la photo floutée.
# Portraits des chapitres en grand (haut 120 à 170) ; objets en bandeau de 330 à ~1140, textes dessous (comme l'interview).
IMGS = {3: ("honda-souichiro-zaikai-1964", (0, 0, 1, 1), 120),
        4: ("art-shokai-sakakibara-brothers-and-honda-1934-japa", (0, 0, 1, 1), 330),
        5: ("art-shokai-hamamatsu-1935", (0, 0, 1, 1), 330),
        6: ("ferruccio-lamborghini", (0, 0, 1, 0.74), 120),
        7: ("lamborghini-1r-fl2", (0, 0.1, 1, 0.91), 330),
        8: ("ferruccio-lamborghini-s-own-ferrari-250-gte-in-the", (0, 0, 1, 1), 330),
        9: ("scuderia-ferrari-monza-1953-enzo-ferrari-mike-hawt", (0, 0, 1, 1), 330),
        10: ("1963-lamborghini-350-gtv-ferruccio-e-canestrini", (0, 0.02, 1, 0.84), 330),
        16: ("tommy-hilfiger-portrait-2009-tommy-hilfiger", (0.15, 0, 0.75, 1), 300),
        18: ("1960-volkswagen-beetle", (0, 0, 1, 1), 330),
        19: ("1960-volkswagen-beetle-type-1-5061414014", (0, 0, 1, 1), 330)}
GRADE = "eq=saturation=0.85:contrast=1.08:brightness=0.04:gamma=1.08,colorbalance=rs=0.04:gs=0.01:bs=-0.03:rm=0.03:bm=-0.03"   # lumineux, chaud (17/12 : « pas trop sombre »)
T = json.load(open("timings.json", encoding="utf-8")); W = T["words"]; DUR = T["voice_end"] + 2.0
n = len(T["lines"]); first = {s: min(w["start"] for w in W if w["s"] == s) for s in range(n)}
cut = {s: (0.0 if s == 0 else first[s] - 0.12) for s in range(n)}
cut[n] = max(w["end"] for w in W if w["s"] == n - 1) + 0.15   # écran final (scène 22), sans voix
n += 1
shutil.rmtree("assets/bg", ignore_errors=True)
BLUR = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:2,eq=brightness=-0.08"
for s, (clip, off) in CLIPS.items():
    d = (cut[s + 1] if s + 1 < n else DUR) - cut[s] + 0.4
    os.makedirs(f"assets/bg/s{s:02d}")
    if clip == "img":   # photo fixe (le zoom lent est fait par reel.html)
        f, (x0, y0, x1, y1), top = IMGS[s]
        fc = f"[0]crop=iw*{x1 - x0}:ih*{y1 - y0}:iw*{x0}:ih*{y0},split[a][b];[a]{BLUR}[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=0:{top},{GRADE}"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"assets/photos/{f}.jpg", "-t", f"{d:.2f}", "-filter_complex", fc, "-r", "30", "-q:v", "3", f"assets/bg/s{s:02d}/%04d.jpg"], check=True)
        print(f"s{s:02d} photo {f[:30]:30s} {d:5.2f} s"); continue
    src = "assets/itw/bourbon-itw.mp4" if clip.startswith("itw") else f"{BANK}/{clip}.mp4"; L = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
    pad = 0.0
    if off is None:   # scène 13 : image calée sur le son de Bourbon (extrait inséré à T["itw"]["t0"])
        off = T["itw"]["a0"] + cut[s] - T["itw"]["t0"]; pad = max(0.0, -off); off = max(0.0, off)
    else: off = max(0.0, min(off, L - d - 0.05))
    loop = ["-stream_loop", "-1"] if d > L - off else []
    if clip == "itw-portrait":   # carte de chapitre Bourbon : son visage en grand
        vf = ["-filter_complex", f"[0]crop=1080:880:0:40,split[a][b];[a]{BLUR}[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=0:200,{GRADE}"]
    elif clip == "itw":
        vf = ["-filter_complex", f"[0]scale=1080:1920,split[a][b];[a]crop=1080:880:0:40,{BLUR}[bg];[b]crop=1080:880:0:40,scale=900:733[fg];[bg][fg]overlay=90:360,{GRADE}" + (f",tpad=start_duration={pad:.3f}:start_mode=clone" if pad else "")]
    else: vf = ["-vf", f"scale=1080:1920,{GRADE}"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *loop, "-ss", f"{off:.2f}", "-i", src, "-t", f"{d:.2f}", *vf, "-r", "30", "-q:v", "4", f"assets/bg/s{s:02d}/%04d.jpg"], check=True)
    print(f"s{s:02d} {clip:18s} {d:5.2f} s")
json.dump({str(s): [round(cut[s], 3), len(os.listdir(f"assets/bg/s{s:02d}"))] for s in CLIPS}, open("assets/bg/cuts.json", "w"))
