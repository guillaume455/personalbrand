"""Fonds vidéo du reel (banque/forge, clips verticaux 1080x1920) -> assets/bg/sNN/0001.jpg ...
Une scène = un clip, coupé sur la voix (même découpage que reel.html : début de scène = 1er mot - 0.12 s).
Étalonnage commun : désaturé, contraste léger, ombres chaudes (bronze). Scène 15 (phrase clé) : pas de fond.
Usage : python3 build-bg.py"""
import json, os, shutil, subprocess
BANK = "../banque/forge"
CLIPS = {0: ("facade-nuit", 0.5), 1: ("aerien-parking", 0.5), 2: ("hesite", 1.0), 3: ("parking-haut", 0.5), 4: ("calculatrice", 0.5),
         5: ("annonces-tel", 0.3), 6: ("lavage", 0.5), 7: ("fumee", 1.0), 8: ("levier", 0.5), 9: ("contrat", 0.3), 10: ("depanneuse", 0.5),
         11: ("graphique", 0.2), 12: ("train-autos", 0.5), 13: ("rue-garees", 0.5), 14: ("surligneur", 0.3), 16: ("remise-cles", 0.3),
         17: ("paiement", 0.5), 18: ("route-nuit", 0.5), 19: ("achat-concession", 0.5), 20: ("poignee-mains", 0.3), 21: ("photo-tel", 0.3),
         22: ("phares-reveal", 0.0)}
GRADE = "eq=saturation=0.55:contrast=1.06:brightness=-0.03,colorbalance=rs=0.05:gs=0.02:bs=-0.05:rm=0.04:gm=0.01:bm=-0.04"
T = json.load(open("timings.json", encoding="utf-8")); W = T["words"]; DUR = T["voice_end"] + 2.0
n = len(T["lines"]); first = {s: min(w["start"] for w in W if w["s"] == s) for s in range(n)}
cut = {s: (0.0 if s == 0 else first[s] - 0.12) for s in range(n)}
cut[n] = max(w["end"] for w in W if w["s"] == n - 1) + 0.15   # écran final (scène 22), sans voix
n += 1
shutil.rmtree("assets/bg", ignore_errors=True)
for s, (clip, off) in CLIPS.items():
    d = (cut[s + 1] if s + 1 < n else DUR) - cut[s] + 0.4
    src = f"{BANK}/{clip}.mp4"; L = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
    off = max(0.0, min(off, L - d - 0.05)); loop = ["-stream_loop", "-1"] if d > L - off else []
    os.makedirs(f"assets/bg/s{s:02d}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *loop, "-ss", f"{off:.2f}", "-i", src, "-t", f"{d:.2f}", "-vf", f"scale=1080:1920,{GRADE}", "-r", "30", "-q:v", "4", f"assets/bg/s{s:02d}/%04d.jpg"], check=True)
    print(f"s{s:02d} {clip:18s} {d:5.2f} s")
json.dump({str(s): [round(cut[s], 3), len(os.listdir(f"assets/bg/s{s:02d}"))] for s in CLIPS}, open("assets/bg/cuts.json", "w"))
