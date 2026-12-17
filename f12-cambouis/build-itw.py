#!/usr/bin/env python3
"""Extrait sonore de Bourbon (scène 13) : assets/itw/bourbon-itw.mp4 (hors dépôt) -> itw.json.
On garde sa phrase « Quand j'achetais des voitures pour les revendre (...) je cherchais des Audi. » (début du clip).
Whisper donne les mots horodatés ; le texte affiché en sous-titres est celui de script.txt (ligne 14, scène 13).
itw.json : a0/a1 = bornes de l'extrait dans le clip, words = mots de la scène 13 en temps relatif à a0.
build-voice.py et estimate.py insèrent cet extrait entre les scènes 12 et 14 ; build-bg.py cale l'image dessus.
Usage : VENV_PYTHON build-itw.py"""
import difflib, json, re, subprocess
import numpy as np
SRC, SCENE, LIMIT = "assets/itw/bourbon-itw.mp4", 13, 5.0   # « Par exemple » commence à 5.1 s
lines = [l.strip() for l in open("script.txt", encoding="utf-8") if l.strip()]
toks = lines[SCENE].split(" ")
norm = lambda w: re.sub(r"[^a-z0-9àâçéèêëîïôûùüÿœ]", "", w.lower().replace("’", "'"))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-t", str(LIMIT), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
from faster_whisper import WhisperModel
segs, _ = WhisperModel("medium", device="cpu", compute_type="int8").transcribe(audio, language="fr", word_timestamps=True, condition_on_previous_text=False)
hyp = []
for sg in segs:
    for x in sg.words:
        w = x.word.strip()
        if hyp and (w[:1] in "'’-" or hyp[-1]["w"][-1:] in "'’-"): hyp[-1]["w"] += w; hyp[-1]["end"] = x.end
        elif w: hyp.append({"w": w, "start": x.start, "end": x.end})
# « le bon coin » (Whisper) = « Leboncoin » (script) : on compare sur le texte collé
S = [norm(w) for w in toks]; Hn = [norm(h["w"]) for h in hyp]
words = [None] * len(toks)
sm = difflib.SequenceMatcher(None, S, Hn, autojunk=False)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if j2 > j1 and i2 > i1:
        t0, t1, n = hyp[j1]["start"], hyp[j2 - 1]["end"], i2 - i1
        for k in range(n): words[i1 + k] = (t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n) if tag != "equal" else (hyp[j1 + k]["start"], hyp[j1 + k]["end"])
    if tag != "equal": print(f"  {tag}: script {S[i1:i2]} / whisper {Hn[j1:j2]}")
assert all(words), "mot du script sans équivalent dans l'extrait"
a0 = max(0.0, words[0][0] - 0.1); a1 = min(LIMIT, words[-1][1] + 0.15)
out = {"src": SRC, "a0": round(a0, 3), "a1": round(a1, 3), "scene": SCENE,
       "words": [{"w": w, "start": round(st - a0, 3), "end": round(et - a0, 3)} for w, (st, et) in zip(toks, words)]}
json.dump(out, open("itw.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"extrait {a0:.2f} -> {a1:.2f} s ({a1 - a0:.2f} s), {len(toks)} mots")
