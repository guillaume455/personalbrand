#!/usr/bin/env python3
"""Mix : voix montée + sons courts et discrets (banque du dépôt, pas de musique), -14 LUFS.
Sons posés sur les mêmes mots que les animations de reel.html. Sortie : assets/audio/mix.wav"""
import json, subprocess
T = json.load(open("timings.json", encoding="utf-8")); W = T["words"]; VEND = T["voice_end"]; DUR = VEND + 2.2
def at(s, pre, k=0):
    l = [w for w in W if w["s"] == s and w["w"].lower().startswith(pre)] or [w for w in W if w["s"] == s]
    return l[k]["start"] - 0.06
last = lambda s: [w for w in W if w["s"] == s][-1]["start"] - 0.06
S1 = lambda s: [w for w in W if w["s"] == s][-1]["end"]
S0 = lambda s: [w for w in W if w["s"] == s][0]["start"] - 0.12
X = "../.claude/skills/media-use/audio/assets/sfx/"
EV = [  # (son, instant, volume)
  ("click-soft", at(4, "1"), 0.35), ("click-soft", S1(4) + 0.15, 0.3), ("click-soft", (S0(5) + S1(5)) / 2, 0.3), ("click-soft", at(6, "zéro"), 0.35),   # compte à rebours
  ("impact-bass-1", at(6, "redémarre"), 0.28),                                                                                                     # démarrage : rien ne se passe
  ("pop", at(7, "plein"), 0.25),                                                                                                                   # coche « un plein suffit »
  ("pop", last(11), 0.25), ("pop", last(12), 0.25), ("pop", last(13), 0.25),                                                                       # les 3 vérifications
  ("whoosh-cinematic", VEND + 0.05, 0.3),                                                                                                          # écran de fin
]
fmt = "aformat=sample_rates=48000:channel_layouts=stereo"
args = ["ffmpeg", "-v", "error", "-y", "-i", "assets/audio/voix-montage.wav"]; fl = [f"[0:a]{fmt}[v]"]; lab = ["[v]"]
for i, (n, t, v) in enumerate(EV):
    args += ["-i", X + n + ".mp3"]; ms = int(max(0, t) * 1000); fl.append(f"[{i + 1}:a]{fmt},volume={v},adelay={ms}|{ms}[e{i}]"); lab.append(f"[e{i}]")
fl.append("".join(lab) + f"amix=inputs={len(lab)}:normalize=0:duration=first,apad=whole_dur={DUR:.3f},atrim=0:{DUR:.3f}")
subprocess.run(args + ["-filter_complex", ";".join(fl), "assets/audio/premix.wav"], check=True)
def lufs(f):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float([l for l in o.splitlines() if "I:" in l][-1].split()[1])
g = -14.0 - lufs("assets/audio/premix.wav")
for _ in range(4):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "assets/audio/premix.wav", "-af", f"volume={g:.2f}dB,alimiter=limit=0.83:attack=3:release=60:level=false", "-ar", "48000", "assets/audio/mix.wav"], check=True)
    l = lufs("assets/audio/mix.wav"); g += -14.0 - l
    if abs(l + 14) < 0.1: break
print(f"mix {DUR:.2f} s, {l:.1f} LUFS, {len(EV)} sons")
