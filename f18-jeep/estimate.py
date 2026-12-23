#!/usr/bin/env python3
"""Minutage provisoire (avant la vraie voix) : durée estimée par mot, au rythme final (+15 %).
Les nombres sont comptés sous leur forme parlée. Écrit timings.json (même format que build-voice.py)."""
import json, re
N = "\u00a0"
SPOKEN = {"2": "deux", "272": "deux cent soixante-douze", "2018.": "deux mille dix-huit", f"43{N}500": "quarante-trois mille cinq cents",
  "21": "vingt et un", f"53{N}494": "cinquante-trois mille quatre cent quatre-vingt-quatorze", f"10{N}000": "dix mille",
  f"1{N}665": "mille six cent soixante-cinq", "150": "cent cinquante", f"8{N}179.": "huit mille cent soixante-dix-neuf", "TVA": "té vé a"}
lines = [l.strip() for l in open("script.txt", encoding="utf-8") if l.strip()]
K = 0.80 / 1.15
EXTRA = {0: 0.3, 2: 0.2, 3: 0.25, 4: 3.85, 5: 0.35, 6: 0.25, 7: 0.35, 10: 0.4, 11: 0.3, 12: 0.35}   # 4 : silence du compte à rebours 3, 2, 1
words, t = [], 0.1
for s, line in enumerate(lines):
    for i, w in enumerate(line.split(" ")):
        sp = SPOKEN.get(w, SPOKEN.get(w.rstrip(".,"), w)); d = 0.05 + 0.062 * len(re.sub(r"[^\wÀ-ÿ]", "", sp))
        words.append({"w": w, "s": s, "i": i, "start": t, "end": t + d}); t += d
        t += 0.12 if w.endswith(",") else 0.32 if w[-1] in ".?:" else 0.0
    t += EXTRA.get(s, 0) / K
for w in words: w["start"] = round(w["start"] * K, 3); w["end"] = round(w["end"] * K, 3)
json.dump({"voice_end": round(words[-1]["end"], 3), "estimated": True, "lines": lines, "words": words}, open("timings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(lines), "plans", len(words), "mots, voix estimée", round(words[-1]["end"], 2), "s")
