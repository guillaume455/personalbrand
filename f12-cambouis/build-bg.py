"""Fonds vidéo du reel « cambouis » (banque/forge, clips verticaux 1080x1920) -> assets/bg/sNN/0001.jpg ...
Une scène = un clip, coupé sur la voix (même découpage que reel.html : début de scène = 1er mot - 0.12 s).
Étalonnage commun : désaturé, contraste léger, ombres chaudes (bronze). Scène 15 (phrase clé) : pas de fond.
Usage : python3 build-bg.py"""
import json, os, shutil, subprocess
BANK = "../banque/forge"
CLIPS = {0: ("dessous", 0.5), 1: ("sablier", 0.5), 2: ("tunnel", 0.0), 3: ("piston", 0.5), 4: ("meca-cles", 0.3), 5: ("diagnostic", 0.5),
         6: ("phares-muscle", 0.5), 7: ("disque", 0.5), 8: ("levier", 0.5), 9: ("tableau-nuit", 0.3), 10: ("bache", 0.5),
         11: ("homme-tel", 0.3), 12: ("calculatrice", 0.5), 13: ("parc-marche", 0.5), 14: ("clavier", 0.5), 15: ("phares-reveal", 0.0),
         16: ("rue-garees", 0.5), 17: ("etoiles", 0.5), 18: ("coffre", 0.3), 19: ("paiement", 0.5), 20: ("route-nuit", 0.5),
         21: ("demarrage", 0.2), 22: ("facade-nuit", 0.5)}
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
