#!/usr/bin/env python3
"""Voix du reel : assets/audio/voix.mp3 (ElevenLabs, voix « GH v1 ») -> assets/audio/voix-montage.wav + timings.json.
1. Whisper (faster-whisper, local) donne les mots horodatés de la voix brute.
2. Les mots du script (script.txt, texte exact) sont alignés sur ceux de Whisper : les sous-titres gardent l'orthographe du script.
3. Chaque blanc entre deux mots est ramené à GAP (coupé au milieu du silence, fondus de 5 ms), sauf les respirations
   voulues (EXTRA, en fin de scène), puis la voix est accélérée x SPEED (hauteur conservée).
4. Les temps des mots sont recalculés sur la voix montée : timings.json (même format que estimate.py).
Scène 13 = Bourbon lui-même : absente de la voix (texte à coller : voix-elevenlabs.txt), extrait inséré par itwlib.py.
Usage : ../scratchpad-venv/bin/python build-voice.py [--python-whisper VENV_PYTHON]"""
import difflib, json, re, subprocess, sys
import numpy as np
from itwlib import insert, splice

SRC, OUT = "assets/audio/voix.mp3", "assets/audio/voix-montage.wav"
SPEED, GAP = 1.15, 0.30                          # GAP en secondes de voix brute
EXTRA = {0: 0.2, 2: 0.5, 5: 0.45, 10: 0.45, 14: 0.45, 15: 0.55, 19: 0.4}   # respirations en fin de scène (voix brute)

lines = [l.strip() for l in open("script.txt", encoding="utf-8") if l.strip()]
script = []
for s, line in enumerate(lines):
    if s == 13: continue        # scène 13 : Bourbon lui-même, extrait inséré après coup (itwlib.py)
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
NUM = {"1": "un", "2": "deux", "3": "trois", "4": "quatre", "15": "quinze", "4e": "quatrième", "4ème": "quatrième", "1/4": "un"}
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
keep, cur = [], max(0.0, script[0]["start"] - 0.12)
for k in range(len(script) - 1):
    e, n = script[k]["end"], script[k + 1]["start"]
    want = GAP if script[k]["s"] == script[k + 1]["s"] else EXTRA.get(script[k]["s"], GAP)
    if script[k]["s"] == script[k + 1]["s"] and not re.search(r"[.,?:]$", script[k]["w"]): want = min(GAP, max(n - e, 0))
    if n - e > want + 0.02:
        keep.append((cur, e + want / 2)); cur = n - want / 2
keep.append((cur, min(dur, script[-1]["end"] + 0.35)))
def mapt(t):  # temps brut -> temps monté (avant vitesse)
    acc = 0.0
    for a, b in keep:
        if t < a: return acc
        if t <= b: return acc + t - a
        acc += b - a
    return acc
parts = [f"[0]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.005,afade=t=out:st={b - a - 0.005:.3f}:d=0.005[p{i}]" for i, (a, b) in enumerate(keep)]
g = ";".join(parts) + ";" + "".join(f"[p{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1,atempo={SPEED}[out]"
TMP = OUT.replace(".wav", "-sans-itw.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", g, "-map", "[out]", "-ar", "48000", "-ac", "1", TMP], check=True)
words = [{**w, "start": round(mapt(w["start"]) / SPEED, 3), "end": round(mapt(w["end"]) / SPEED, 3)} for w in script]
words, ins, itw = insert(words)
gain = splice(TMP, OUT, itw); print(f"extrait Bourbon inséré à {itw['at']:.2f} s ({ins:.2f} s, gain {gain:+.1f} dB)")
vend = round(sum(b - a for a, b in keep) / SPEED + ins, 3)
json.dump({"voice_end": vend, "estimated": False, "lines": lines, "words": words, "itw": itw}, open("timings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(keep)} morceaux, voix montée {vend:.2f} s, vidéo {vend + 2:.2f} s")
