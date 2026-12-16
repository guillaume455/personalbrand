#!/usr/bin/env python3
"""Minutage provisoire (avant la vraie voix) : durée estimée par mot, voix déjà accélérée.
Écrit timings.json : une scène par ligne de script.txt (la dernière ligne coupée en deux)."""
import json, re
lines = [l.strip() for l in open("script.txt", encoding="utf-8") if l.strip()]
last = lines.pop(); a, b = last.split(". ", 1); lines += [a + ".", b]
TARGET = 48.5
EXTRA = {0: 0.25, 9: 0.6, 14: 0.45, 15: 0.6}   # temps de respiration voulus après ces scènes (à reprendre au montage de la voix)
words, t = [], 0.15
for s, line in enumerate(lines):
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
json.dump({"voice_end": round(t * k, 3), "estimated": True, "lines": lines, "words": words},
          open("timings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(lines), "scènes", len(words), "mots", round(t * k, 2), "s")
