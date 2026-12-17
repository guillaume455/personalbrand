#!/usr/bin/env python3
"""Minutage provisoire (avant la vraie voix) : durée estimée par mot, voix déjà accélérée.
Écrit timings.json : une scène par ligne de script.txt (la dernière ligne coupée en deux)."""
import json, re
from itwlib import insert
lines = [l.strip() for l in open("script.txt", encoding="utf-8") if l.strip()]
TARGET = 40.5   # voix off seule ; + extrait de Bourbon (~5.4 s)
EXTRA = {0: 0.2, 2: 0.5, 5: 0.45, 10: 0.45, 14: 0.45, 15: 0.55, 19: 0.4}   # temps de respiration voulus après ces scènes (à reprendre au montage de la voix)
words, t = [], 0.15
for s, line in enumerate(lines):
    if s == 13: continue        # scène 13 : Bourbon lui-même (itw.json)
    toks = line.replace(" ?", " ?").replace(" :", " :").split(" ")
    for i, w in enumerate(toks):
        letters = len(re.sub(r"[^\wÀ-ÿ]", "", w))
        d = 0.05 + 0.062 * letters
        words.append({"w": w.replace(" ", " "), "s": s, "i": i, "start": t, "end": t + d}); t += d
        p = 0.12 if w.endswith(",") else 0.22 if w.endswith(":") else 0.32 if w[-1] in ".?" else 0.0
        t += p
    t += EXTRA.get(s, 0)
k = TARGET / t
for w in words: w["start"] = round(w["start"] * k, 3); w["end"] = round(w["end"] * k, 3)
words, ins, itw = insert(words)
json.dump({"voice_end": round(t * k + ins, 3), "estimated": True, "lines": lines, "words": words, "itw": itw},
          open("timings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(lines), "scènes", len(words), "mots", round(t * k + ins, 2), "s")
