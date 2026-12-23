#!/usr/bin/env python3
"""Minutage provisoire (avant la vraie voix) : durée estimée par mot, voix à vitesse naturelle.
Les nombres sont comptés sous leur forme parlée. Écrit timings.json (même format que build-voice.py)."""
import json, re
SPOKEN = {"2009.": "deux mille neuf", "6.2,": "six deux", "400": "quatre cents", "3": "trois", "100\u00a0000": "cent mille",
  "28\u00a0250.": "vingt-huit mille deux cent cinquante", "28\u00a0250": "vingt-huit mille deux cent cinquante",
  "36\u00a0750": "trente-six mille sept cent cinquante", "8\u00a0500": "huit mille cinq cents", "350": "trois cent cinquante",
  "8\u00a0150": "huit mille cent cinquante", "V8": "vé huit"}
lines = [l.strip() for l in open("script.txt", encoding="utf-8") if l.strip()]
K = 0.80
EXTRA = {0: 0.25, 3: 0.2, 4: 3.3, 5: 0.35, 7: 0.3, 8: 0.25, 9: 0.2, 10: 0.35, 11: 0.3}   # 4 : silence du compte à rebours 3, 2, 1
words, t = [], 0.1
for s, line in enumerate(lines):
    for i, w in enumerate(line.split(" ")):
        sp = SPOKEN.get(w, w); d = 0.05 + 0.062 * len(re.sub(r"[^\wÀ-ÿ]", "", sp))
        words.append({"w": w, "s": s, "i": i, "start": t, "end": t + d}); t += d
        t += 0.12 if w.endswith(",") else 0.32 if w[-1] in ".?:" else 0.0
    t += EXTRA.get(s, 0) / K
for w in words: w["start"] = round(w["start"] * K, 3); w["end"] = round(w["end"] * K, 3)
json.dump({"voice_end": round(words[-1]["end"], 3), "estimated": True, "lines": lines, "words": words}, open("timings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(lines), "plans", len(words), "mots, voix estimée", round(words[-1]["end"], 2), "s")
for s in range(len(lines)): ws=[w for w in words if w["s"]==s]; print(s, ws[0]["start"], ws[-1]["end"])
