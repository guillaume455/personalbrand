#!/usr/bin/env python3
"""Mix : voix montée + sons courts et discrets (banque du dépôt, pas de musique), -14 LUFS.
Sons posés sur les mêmes mots que les animations de reel.html (gabarit « Devine la marge »). Sortie : assets/audio/mix.wav"""
import json, subprocess
T = json.load(open("timings.json", encoding="utf-8")); W = T["words"]; VEND = T["voice_end"]; DUR = VEND + 1.2   # END_HOLD de reel.html
def at(s, pre, k=0):
    l = [w for w in W if w["s"] == s and w["w"].lower().startswith(pre)] or [w for w in W if w["s"] == s]
    return l[k]["start"] - 0.06
last = lambda s: [w for w in W if w["s"] == s][-1]["start"] - 0.06
S1 = lambda s: [w for w in W if w["s"] == s][-1]["end"]
S0 = lambda s: [w for w in W if w["s"] == s][0]["start"] - 0.12
X = "../.claude/skills/media-use/audio/assets/sfx/"
F0 = lambda s: [w for w in W if w["s"] == s][0]["start"]
CD = F0(5) - 3.1   # début du compte à rebours (même règle que lib/devine-la-marge.js)
EV = [  # (son, instant, volume) : mêmes mots que les animations de reel.html (épisode 2, Jeep)
  ("pop", at(1, "43"), 0.25),                                                                                 # l'étiquette ACHAT se pose
  ("pop", at(2, "révision") + 0.2, 0.2), ("pop", at(2, "pneus") + 0.2, 0.2), ("pop", at(2, "rien") + 0.2, 0.2), # trois lignes cochées
  ("impact-bass-2", at(3, "vendu"), 0.26),                                                                    # tampon VENDU
  ("click", CD, 0.4), ("click", CD + 1.0, 0.4), ("click", CD + 2.0, 0.4),                                     # compte à rebours 3, 2, 1
  ("impact-bass-1", at(5, "53"), 0.3), ("sparkle", at(5, "53") + 0.75, 0.18),                                 # révélation du prix de vente
  ("whoosh-short", at(6, "10"), 0.22),                                                                        # + 9 994 € en grand
  ("glitch-1", at(7, "gagné") + 0.1, 0.16),                                                                   # l'écart se fige et se fait barrer
  ("pop", at(8, "1"), 0.22), ("pop", at(9, "150"), 0.22),                                                     # TVA, transport
  ("sparkle", at(10, "8"), 0.2),                                                                              # il reste 8 179 €
  ("impact-bass-2", at(11, "43"), 0.26),                                                                      # 43 500 € SORTIS D'ABORD
  ("impact-bass-1", at(12, "débute"), 0.24),                                                                  # tampon PAS QUAND ON DÉBUTE
  ("whoosh-cinematic", S0(13), 0.3),                                                                          # écran de fin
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
