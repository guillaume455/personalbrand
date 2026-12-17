"""Fonds vidéo du reel « cambouis » (banque/forge, clips verticaux 1080x1920) -> assets/bg/sNN/0001.jpg ...
Une scène = un clip, coupé sur la voix (même découpage que reel.html : début de scène = 1er mot - 0.12 s).
Étalonnage commun : lumineux, légèrement désaturé, ombres chaudes (bronze). Bourbon (scènes 12 à 14, et sa propre voix en scène 13) : extrait d'interview fourni par Guillaume (assets/itw/, hors dépôt), recadré sur lui
(sans les sous-titres ni le logo incrustés) en fenêtre 900x733 à (90, 360), sur fond flouté.
Usage : python3 build-bg.py"""
import json, os, shutil, subprocess
BANK = "../banque/forge"
CLIPS = {0: ("dessous", 0.5), 1: ("sablier", 0.5), 2: ("aerien-rangees", 0.5), 3: ("piston", 0.5), 4: ("meca-cles", 0.3), 5: ("diagnostic", 0.5),
         6: ("phares-muscle", 0.5), 7: ("disque", 0.5), 8: ("levier", 0.5), 9: ("achat-concession", 0.5), 10: ("bache", 0.5),
         11: ("homme-tel", 0.3), 12: ("itw", 24.0), 13: ("itw", None), 14: ("itw", 16.0), 15: ("showroom", 0.5),
         16: ("rue-garees", 0.5), 17: ("etoiles", 0.5), 18: ("coffre", 0.3), 19: ("paiement", 0.5), 20: ("aerien-parking", 0.5),
         21: ("demarrage", 0.2), 22: ("facade-nuit", 0.5)}
GRADE = "eq=saturation=0.85:contrast=1.08:brightness=0.04:gamma=1.08,colorbalance=rs=0.04:gs=0.01:bs=-0.03:rm=0.03:bm=-0.03"   # lumineux, chaud (17/12 : « pas trop sombre »)
T = json.load(open("timings.json", encoding="utf-8")); W = T["words"]; DUR = T["voice_end"] + 2.0
n = len(T["lines"]); first = {s: min(w["start"] for w in W if w["s"] == s) for s in range(n)}
cut = {s: (0.0 if s == 0 else first[s] - 0.12) for s in range(n)}
cut[n] = max(w["end"] for w in W if w["s"] == n - 1) + 0.15   # écran final (scène 22), sans voix
n += 1
shutil.rmtree("assets/bg", ignore_errors=True)
for s, (clip, off) in CLIPS.items():
    d = (cut[s + 1] if s + 1 < n else DUR) - cut[s] + 0.4
    src = "assets/itw/bourbon-itw.mp4" if clip == "itw" else f"{BANK}/{clip}.mp4"; L = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
    pad = 0.0
    if off is None:   # scène 13 : image calée sur le son de Bourbon (extrait inséré à T["itw"]["t0"])
        off = T["itw"]["a0"] + cut[s] - T["itw"]["t0"]; pad = max(0.0, -off); off = max(0.0, off)
    else: off = max(0.0, min(off, L - d - 0.05))
    loop = ["-stream_loop", "-1"] if d > L - off else []
    os.makedirs(f"assets/bg/s{s:02d}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *loop, "-ss", f"{off:.2f}", "-i", src, "-t", f"{d:.2f}", *(["-filter_complex", f"[0]scale=1080:1920,split[a][b];[a]crop=1080:880:0:40,scale=-2:1920,crop=1080:1920,boxblur=40:2,eq=brightness=-0.06[bg];[b]crop=1080:880:0:40,scale=900:733[fg];[bg][fg]overlay=90:360,{GRADE}" + (f",tpad=start_duration={pad:.3f}:start_mode=clone" if pad else "")] if clip == "itw" else ["-vf", f"scale=1080:1920,{GRADE}"]), "-r", "30", "-q:v", "4", f"assets/bg/s{s:02d}/%04d.jpg"], check=True)
    print(f"s{s:02d} {clip:18s} {d:5.2f} s")
json.dump({str(s): [round(cut[s], 3), len(os.listdir(f"assets/bg/s{s:02d}"))] for s in CLIPS}, open("assets/bg/cuts.json", "w"))
