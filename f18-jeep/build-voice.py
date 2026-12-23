#!/usr/bin/env python3
"""Voix du reel : assets/audio/voix.mp3 (ElevenLabs, voix « GH v1 ») -> assets/audio/voix-montage.wav + timings.json.
1. Whisper (faster-whisper, local) donne les mots horodatés de la voix brute.
2. Les mots du script (script.txt, texte exact) sont alignés sur ceux de Whisper : les sous-titres gardent l'orthographe du script.
3. Chaque blanc entre deux mots est ramené à GAP (coupé au milieu du silence, fondus de 5 ms), sauf les respirations
   voulues (EXTRA, en fin de scène), puis la voix est accélérée x SPEED (hauteur conservée).
4. Les temps des mots sont recalculés sur la voix montée : timings.json (même format que estimate.py).
Texte à coller dans ElevenLabs : voix-elevenlabs.txt (script.txt = le même texte, découpé en plans).
Usage : ../scratchpad-venv/bin/python build-voice.py [--python-whisper VENV_PYTHON]"""
import difflib, json, re, subprocess, sys
import numpy as np

import os
SRC = os.environ.get("VB_SRC", "assets/audio/voix.mp3"); OUT = os.environ.get("VB_OUT", "assets/audio/voix-montage.wav")
SCRIPT, TIMINGS = os.environ.get("VB_SCRIPT", "script.txt"), os.environ.get("VB_TIMINGS", "timings.json")   # variantes d'accroche : hooks.py
SPEED, GAP = 1.15, 0.15   # rythme +15 %, comme les autres Reels (demande de Guillaume)
END_HOLD_NOTE = "écran de fin : END_HOLD de reel.html"
SUSP, PRE = 0.45, 0.13                         # pause après « … », marge gardée avant chaque mot                          # GAP en secondes de voix brute
HOLD = {0, 2, 3, 4, 5, 6, 7, 10, 11, 12}
NATURAL = set()   # lignes dont les blancs internes sont gardés tels quels (« Moins 350 de révision : 8 150 TTC » sonnait précipité)
SLOW = {7}      # lignes laissées à vitesse naturelle (la voix les dit déjà vite)
COLON = 0.35    # pause gardée après « : » à l'intérieur d'une ligne   # lignes dont la pause de fin est imposée même si la voix enchaîne (4 : silence du compte à rebours)
EXTRA = {0: 0.3, 2: 0.25, 3: 0.25, 4: 3.85, 5: 0.35, 6: 0.25, 7: 0.35, 10: 0.4, 11: 0.3, 12: 0.35}   # 4 : silence du compte à rebours (3,85 s brutes = 3,35 s après accélération) ; ailleurs, respirations en fin de plan (voix non accélérée)
if os.environ.get("VB_EXTRA"): EXTRA = {int(k): v for k, v in json.loads(os.environ["VB_EXTRA"]).items()}

lines = [l.strip() for l in open(SCRIPT, encoding="utf-8") if l.strip()]
script = []
for s, line in enumerate(lines):
    for i, w in enumerate(line.replace(" ?", " ?").replace(" :", " :").split(" ")):
        script.append({"w": w.replace(" ", " "), "s": s, "i": i})
norm = lambda w: re.sub(r"[^a-z0-9àâçéèêëîïôûùüÿœ]", "", w.lower().replace("’", "'"))

# 1. Whisper
from faster_whisper import WhisperModel
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
model = WhisperModel("medium", device="cpu", compute_type="int8")
# Sur la voix entière, Whisper saute parfois une phrase : on transcrit par tranches de 6 à 12 s coupées dans les silences
SR = 16000; fr = int(SR * 0.05); en = np.array([np.sqrt(np.mean(audio[k:k + fr] ** 2) + 1e-12) for k in range(0, len(audio), fr)])
cuts, pos = [0], 0
while len(audio) - pos > 12 * SR:
    lo, hi = (pos + 6 * SR) // fr, (pos + 12 * SR) // fr
    pos = (lo + int(np.argmin(en[lo:hi]))) * fr; cuts.append(pos)
cuts.append(len(audio))
hyp = []
for c0, c1 in zip(cuts, cuts[1:]):
    segs, _ = model.transcribe(audio[c0:c1], language="fr", word_timestamps=True, condition_on_previous_text=False)
    for sg in segs:
        for x in sg.words:
            w = x.word.strip(); st, et = x.start + c0 / SR, x.end + c0 / SR
            if hyp and (w[:1] in "'’-" or hyp[-1]["w"][-1:] in "'’-"):  # c' + est, -toi, -revente : un seul mot
                hyp[-1]["w"] += w; hyp[-1]["end"] = et
            elif w: hyp.append({"w": w, "start": st, "end": et})
NUM = {}   # le script garde les chiffres ; « numéro un » / « 1 » s alignent par remplacement (difflib)
for h in hyp: h["w"] = NUM.get(h["w"].strip(".,?"), h["w"])
# Whisper découpe parfois « l'achat-revente » ou « c'est » autrement : on compare lettre à lettre par mot normalisé
H = [norm(h["w"]) for h in hyp]; Sx = [norm(w["w"]) for w in script]
sm = difflib.SequenceMatcher(None, Sx, H, autojunk=False)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        for k in range(i2 - i1): script[i1 + k].update(start=hyp[j1 + k]["start"], end=hyp[j1 + k]["end"])
    elif j2 > j1:  # remplacement : on répartit l'intervalle Whisper sur les mots du script
        t0, t1 = hyp[j1]["start"], hyp[j2 - 1]["end"]; n = i2 - i1
        for k in range(n): script[i1 + k].update(start=t0 + (t1 - t0) * k / max(n, 1), end=t0 + (t1 - t0) * (k + 1) / max(n, 1))
# 2 bis. Mots sautés par Whisper (ex. « Numéro 2. Porsche. ») : on retranscrit seulement le trou entre les voisins trouvés
k = 0
while k < len(script):
    if "start" in script[k]: k += 1; continue
    k2 = k
    while k2 < len(script) and "start" not in script[k2]: k2 += 1
    a0 = script[k - 1]["end"] if k else 0.0; a1 = script[k2]["start"] if k2 < len(script) else len(audio) / SR
    segs, _ = model.transcribe(audio[int(a0 * SR):int(a1 * SR)], language="fr", word_timestamps=True, condition_on_previous_text=False)
    loc = [{"w": x.word.strip(), "start": x.start + a0, "end": min(x.end + a0, a1)} for sg in segs for x in sg.words if x.word.strip()]
    sub = difflib.SequenceMatcher(None, [norm(w["w"]) for w in script[k:k2]], [norm(x["w"]) for x in loc], autojunk=False)
    for tag, i1, i2, j1, j2 in sub.get_opcodes():
        if j2 > j1 and tag in ("equal", "replace"):
            t0, t1, n = loc[j1]["start"], loc[j2 - 1]["end"], i2 - i1
            for q in range(n): script[k + i1 + q].update(start=t0 + (t1 - t0) * q / n, end=t0 + (t1 - t0) * (q + 1) / n)
    print("  retranscrit", [w["w"] for w in script[k:k2]], "->", [x["w"] for x in loc])
    k = k2
miss = [w["w"] for w in script if "start" not in w]
for k, w in enumerate(script):  # mots sans équivalent : interpolés entre voisins
    if "start" not in w:
        prev = next((script[j]["end"] for j in range(k - 1, -1, -1) if "end" in script[j]), 0.0)
        nxt = next((script[j]["start"] for j in range(k + 1, len(script)) if "start" in script[j]), prev + 0.3)
        w.update(start=prev, end=nxt)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag != "equal": print(f"  {tag}: script {Sx[i1:i2]} / whisper {H[j1:j2]}")
print("mots Whisper", len(hyp), "| script", len(script), "| écarts", sum(1 for t in sm.get_opcodes() if t[0] != "equal"), "| non trouvés", miss)

# 3. Montage : garder [début du mot - marge, fin + marge], blancs ramenés à GAP
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout)
keep, pad, cur = [], [], max(0.0, script[0]["start"] - 0.12)
THR = max(0.02, 0.15 * float(np.percentile(en, 95)))      # seuil d'énergie parole
print("THR", round(THR, 4))
def snap(e, n):  # recale fin / début sur l'énergie réelle : Whisper rate souvent l'attaque (« mille » de 1945)
    fe, fn = int(e * SR / fr), int(n * SR / fr)
    q, k = 0, fn - 1
    while k > fe and q < 3: q = q + 1 if en[k] < THR else 0; k -= 1
    on = (k + 1 + q) * fr / SR if k > fe else n
    q, k = 0, fe
    while k < fn and q < 3: q = q + 1 if en[k] < THR else 0; k += 1
    off = (k - q) * fr / SR if k < fn else e
    return (max(e, off), min(n, on)) if off < on else (e, n)
# Fin de ligne et début de la suivante collés (mots interpolés, ex. « 36 750 euros, 8 500 euros ») : on cherche le vrai blanc autour
for k in range(len(script) - 1):
    if script[k]["s"] == script[k + 1]["s"] or script[k + 1]["start"] - script[k]["end"] > 0.05: continue
    c = (script[k]["end"] + script[k + 1]["start"]) / 2; f0, f1 = int((c - 0.9) * SR / fr), int((c + 0.9) * SR / fr)
    best, run0 = (0, None), None
    for f in range(max(f0, 0), min(f1, len(en))):
        if en[f] < THR: run0 = f if run0 is None else run0
        else:
            if run0 is not None and f - run0 > best[0]: best = (f - run0, run0)
            run0 = None
    if best[1] is not None and best[0] >= 3:
        a0, a1 = best[1] * fr / SR, (best[1] + best[0]) * fr / SR
        print(f"  blanc retrouvé {script[k]['w']} / {script[k + 1]['w']} : {a0:.2f} à {a1:.2f}")
        script[k]["end"] = min(max(a0, script[k]["start"] + 0.1), a1); script[k + 1]["start"] = a1
for k in range(len(script) - 1):
    e, n = snap(script[k]["end"], script[k + 1]["start"])
    if abs(e - script[k]["end"]) + abs(n - script[k + 1]["start"]) > 0.12: print(f"  snap {script[k]['w']} / {script[k + 1]['w']}: fin {e - script[k]['end']:+.2f} début {n - script[k + 1]['start']:+.2f}")
    want = GAP if script[k]["s"] == script[k + 1]["s"] else EXTRA.get(script[k]["s"], GAP)
    if script[k]["s"] == script[k + 1]["s"] and not re.search(r"[.,?:…]$", script[k]["w"]): want = min(GAP, max(n - e, 0))
    if script[k]["s"] == script[k + 1]["s"] and script[k]["w"].endswith(":"): want = COLON
    if script[k]["s"] == script[k + 1]["s"] and script[k]["s"] in NATURAL: want = max(want, n - e)
    if script[k]["w"].endswith(("…", "?")): want = max(want, SUSP)          # points de suspension : vraie pause
    if n - e > want + 0.02:
        pre = min(want, max(PRE, want / 2))                             # Whisper place souvent le début du mot trop tard : marge avant
        if n < script[k + 1]["start"] - 0.05: pre = min(pre, 0.05)   # attaque recalée sur l'énergie : petite marge suffit
        keep.append((cur, e + want - pre)); pad.append(0.0); cur = n - pre
    elif n - e < want - 0.05 and script[k]["s"] != script[k + 1]["s"] and script[k]["s"] in HOLD:  # blanc naturel trop court : on ajoute du silence
        m = (e + n) / 2; keep.append((cur, m)); pad.append(want - (n - e)); cur = m
keep.append((cur, min(dur, script[-1]["end"] + 0.35))); pad.append(0.0)
if os.environ.get("VB_DEBUG"):
    for w in script: print(f"    {w['s']:2d} {w['w']:<16} {w['start']:7.2f} {w['end']:7.2f}")
    print("    keep", [(round(a, 2), round(b, 2)) for a, b in keep], "pad", [round(z, 2) for z in pad])
TP = [1.0 if any(w["s"] in SLOW and a - 0.05 <= w["start"] < b for w in script) else SPEED for a, b in keep]   # tempo de chaque morceau
def mapt(t):  # temps brut -> temps monté (après tempo)
    acc = 0.0
    for (a, b), z, tp in zip(keep, pad, TP):
        if t < a: return acc
        if t <= b: return acc + (t - a) / tp
        acc += (b - a + z) / tp
    return acc
parts = [f"[0]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.005,afade=t=out:st={b - a - 0.005:.3f}:d=0.005" + (f",apad=pad_dur={pad[i]:.3f}" if pad[i] else "") + (f",atempo={TP[i]}" if TP[i] != 1 else "") + f"[p{i}]" for i, (a, b) in enumerate(keep)]
g = ";".join(parts) + ";" + "".join(f"[p{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", g, "-map", "[out]", "-ar", "48000", "-ac", "1", OUT], check=True)
words = [{**w, "start": round(mapt(w["start"]), 3), "end": round(mapt(w["end"]), 3)} for w in script]
vend = round(sum((b - a + z) / tp for (a, b), z, tp in zip(keep, pad, TP)), 3)
json.dump({"voice_end": vend, "estimated": False, "lines": lines, "words": words}, open(TIMINGS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(keep)} morceaux, voix montée {vend:.2f} s, vidéo {vend + 1.2:.2f} s")
