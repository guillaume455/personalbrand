#!/usr/bin/env python3
"""Minutage provisoire (avant la vraie voix) : durée estimée par mot, voix à vitesse naturelle.
Écrit timings.json (même format que build-voice.py) ; remplacé dès que la voix ElevenLabs est là."""
import json, re
lines = [l.strip() for l in open("script.txt", encoding="utf-8") if l.strip()]
K = 0.80                                                    # calé sur la voix GH v1 du Ferrari : environ 3,4 mots par seconde
EXTRA = {1: 0.3, 2: 0.25, 6: 0.35, 7: 0.3, 9: 0.35, 13: 0.35, 14: 0.2}
words, t = [], 0.1
for s, line in enumerate(lines):
    for i, w in enumerate(line.split(" ")):
        d = 0.05 + 0.062 * len(re.sub(r"[^\wÀ-ÿ]", "", w))
        words.append({"w": w, "s": s, "i": i, "start": t, "end": t + d}); t += d
        t += 0.12 if w.endswith(",") else 0.32 if w[-1] in ".?" else 0.0
    t += EXTRA.get(s, 0)
for w in words: w["start"] = round(w["start"] * K, 3); w["end"] = round(w["end"] * K, 3)
json.dump({"voice_end": round(t * K, 3), "estimated": True, "lines": lines, "words": words}, open("timings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(lines), "plans", len(words), "mots, voix estimée", round(t * K, 2), "s")
