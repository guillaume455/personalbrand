#!/usr/bin/env python3
"""Variantes d'accroche du reel : la nouvelle accroche (input/hooks/hookN.mp3) est posée devant la voix validée.
Les plans de l'accroche prennent les numéros 19, 20, 21 ; ceux du reel gardent leurs numéros (0 à 18), donc reel.html?v=N
réutilise toutes les scènes validées. SKIP = 1 retire le plan 0 du reel (quand l'accroche dit déjà les 16 800 €).
Sorties : hooks/script-vN.txt, assets/audio/voix-vN.wav, assets/audio/mix-vN.wav, timings-vN.json.
Usage : VENV_PYTHON hooks.py N"""
import json, os, subprocess, sys
N = int(sys.argv[1]); PY = sys.executable
HOOKS = {
 1: (["Et si cette Ferrari m'avait fait perdre près de 200 000 euros ?", "Laisse-moi t'expliquer."], 0),
 2: (["360 000 euros sans acheter une seule voiture.", "Et moi, j'ai préféré immobiliser 49 000 euros dans une Ferrari."], 0),
 3: (["200 000 euros.", "C'est ce que m'a coûté cette Ferrari.", "Et je ne parle pas de son prix d'achat."], 0),
 4: (["Comment gagner 360 000 euros sans acheter une seule voiture ?", "Je me suis posé la question après avoir perdu de l'argent sur cette Ferrari."], 0),
 5: (["J'ai perdu 16 800 euros sur cette Ferrari.", "Mais sur le papier, mon erreur représente près de 200 000 euros."], 1),
 7: (["Cette Ferrari, c'est probablement l'une de mes plus grosses erreurs dans l'automobile.", "Et quand tu vas voir les chiffres, tu vas comprendre pourquoi."], 0),
}
BODY_EXTRA = {2: 0.3, 3: 0.3, 8: 0.35, 12: 0.4, 15: 0.3, 16: 0.4}
hook, skip = HOOKS[N]; nh = len(hook)
body = [l.strip() for l in open("script.txt", encoding="utf-8") if l.strip()]
os.makedirs("hooks", exist_ok=True)
open(f"hooks/script-v{N}.txt", "w", encoding="utf-8").write("\n".join(hook + body[skip:]) + "\n")
# voix brute : accroche + 0,5 s + reel (à partir du plan SKIP)
cut = json.load(open("hooks/raw-starts.json"))[skip] if skip else 0.0
raw = f"assets/audio/raw-v{N}.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"input/hooks/hook{N}.mp3", "-i", "assets/audio/voix.mp3", "-filter_complex",
  f"[0:a]aresample=44100,aformat=channel_layouts=mono,apad=pad_dur=0.5[h];[1:a]aresample=44100,aformat=channel_layouts=mono,atrim=start={cut},asetpts=PTS-STARTPTS[b];[h][b]concat=n=2:v=0:a=1",
  "-ar", "44100", raw], check=True)
extra = {i: 0.25 for i in range(nh - 1)}; extra[nh - 1] = 0.4
extra.update({k - skip + nh: v for k, v in BODY_EXTRA.items() if k >= skip})
env = {**os.environ, "VB_SRC": raw, "VB_OUT": f"assets/audio/voix-v{N}.wav", "VB_SCRIPT": f"hooks/script-v{N}.txt",
       "VB_TIMINGS": f"timings-v{N}.json", "VB_EXTRA": json.dumps(extra)}
subprocess.run([PY, "build-voice.py"], env=env, check=True)
T = json.load(open(f"timings-v{N}.json", encoding="utf-8"))
mp = lambda j: 19 + j if j < nh else j - nh + skip
for w in T["words"]: w["s"] = mp(w["s"])
T["lines"] = body + hook; T["hook"] = list(range(19, 19 + nh)); T["skip"] = skip
json.dump(T, open(f"timings-v{N}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# mix : impact sur le chiffre de l'accroche, fin du compteur 360 000, logo ; -14 LUFS
W = T["words"]; DUR = T["voice_end"] + 1.5
IMP = {7: "chiffres"}   # mot qui porte l'impact quand l'accroche n'a pas de chiffre
num = next((w for w in W if w["s"] >= 19 and (w["w"].startswith(IMP[N]) if N in IMP else w["w"][:1].isdigit())), next(w for w in W if w["s"] >= 19))
t_imp = max(0.0, num["start"] - 0.12)
t_360 = next(w for w in W if w["s"] == 12 and w["w"].startswith("360"))["start"] + 1.13
t_logo = min(w["start"] for w in W if w["s"] == 18) - 0.22
X = "../.claude/skills/media-use/audio/assets/sfx/"
fmt = "aformat=sample_rates=48000:channel_layouts=stereo"
d = lambda t: f"adelay={int(t * 1000)}|{int(t * 1000)}"
pre = f"assets/audio/premix-v{N}.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"assets/audio/voix-v{N}.wav", "-i", X + "impact-bass-1.mp3", "-i", X + "impact-bass-2.mp3", "-i", X + "whoosh-cinematic.mp3",
  "-filter_complex", f"[0:a]{fmt}[v];[1:a]{fmt},volume=0.45,{d(t_imp)}[a];[2:a]{fmt},volume=0.4,{d(t_360)}[b];[3:a]{fmt},volume=0.35,{d(t_logo)}[c];"
  f"[v][a][b][c]amix=inputs=4:normalize=0:duration=first,apad=whole_dur={DUR:.3f},atrim=0:{DUR:.3f}", pre], check=True)
def lufs(f):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float([l for l in o.splitlines() if "I:" in l][-1].split()[1])
g = -14.0 - lufs(pre)
for _ in range(3):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", f"volume={g:.2f}dB,alimiter=limit=0.83:attack=3:release=60:level=false", "-ar", "48000", f"assets/audio/mix-v{N}.wav"], check=True)
    l = lufs(f"assets/audio/mix-v{N}.wav"); g += -14.0 - l
    if abs(l + 14) < 0.1: break
print(f"v{N} : vidéo {DUR:.2f} s, impact {t_imp:.2f}, mix {l:.1f} LUFS")
