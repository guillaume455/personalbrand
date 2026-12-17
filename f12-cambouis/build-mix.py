#!/usr/bin/env python3
"""Mixage du reel « cambouis » : voix montée + musique (tendue jusqu'à la morale, puis posée, fondu de 2 s) + bruitages,
musique baissée sous la voix (sidechain) et creusée sur « personne ne s'y attend », puis loudnorm -16 LUFS -> assets/audio/mix.wav.
Musiques (licence Envato, hors dépôt) : assets/music/tendu.mp3 (banque/musiques/running-night.mp3)
et assets/music/pose.mp3 (banque/musiques/fresh.mp3). Bruitages : ../.claude/skills/media-use/audio/assets/sfx/."""
import re, os, json, subprocess
T = json.load(open("timings.json", encoding="utf-8")); WORDS = T["words"]; VEND = T["voice_end"]; DUR = VEND + 2.0
S0 = lambda s: next(w for w in WORDS if w["s"] == s)["start"]
S1 = lambda s: [w for w in WORDS if w["s"] == s][-1]["end"]
wf = lambda s, p: next(w for w in WORDS if w["s"] == s and p in w["w"].lower())["start"]
SFX = "../.claude/skills/media-use/audio/assets/sfx/"
XF = S0(20) - 0.4                                   # bascule tendu -> posé sur la morale
ev = [(wf(0, "cambouis"), "impact-bass-1.mp3", 0.45)]                       # « le cambouis »
ev += [(wf(1, "quatrième"), "pop.mp3", 0.25), (wf(1, "surprendre"), "riser.mp3", 0.12)]
ev += [(S0(s) - 0.15, "whoosh-cinematic.mp3", 0.28) for s in (3, 6, 11, 16)]   # cartes de chapitre
ev += [(wf(5, "réparait"), "click.mp3", 0.35), (wf(8, "nul"), "impact-bass-2.mp3", 0.3), (wf(14, "feed"), "click.mp3", 0.35), (wf(14, "okr"), "pop.mp3", 0.3)]
ev += [(wf(15, "personne"), "riser.mp3", 0.12), (wf(18, "cambouis"), "click.mp3", 0.3), (wf(19, "jeans"), "click.mp3", 0.35)]
ev += [(S1(21) + 0.15, "whoosh-short.mp3", 0.3)]                            # écran final
inp = ["-i", "assets/audio/voix-montage.wav", "-i", "assets/music/tendu.mp3", "-i", "assets/music/pose.mp3"] + sum((["-i", SFX + f] for _, f, _ in ev), [])
k0, k1 = S0(15) - 0.1, S1(15) + 0.2                 # « personne ne s'y attend » : musique creusée
fc = [f"[0]apad=whole_dur={DUR:.3f},asplit=2[v][vk]",
      f"[1]atrim=0:{XF + 2:.3f},asetpts=PTS-STARTPTS,volume=0.11,afade=t=out:st={XF:.3f}:d=2[m1]",
      f"[2]atrim=0:{DUR - XF:.3f},asetpts=PTS-STARTPTS,volume=0.15,afade=t=in:d=2,afade=t=out:st={DUR - XF - 1.6:.3f}:d=1.6,adelay={int(XF * 1000)}:all=1[m2]",
      f"[m1][m2]amix=inputs=2:normalize=0:duration=longest,apad=whole_dur={DUR:.3f},volume='if(between(t,{k0:.2f},{k1:.2f}),0.35,1)':eval=frame[m]",
      "[m][vk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md]"]
labs = []
for i, (t, f, g) in enumerate(ev):
    fc.append(f"[{3 + i}]volume={g},adelay={int(t * 1000)}:all=1[s{i}]"); labs.append(f"[s{i}]")
fc.append(f"[v][md]{''.join(labs)}amix=inputs={2 + len(labs)}:normalize=0:duration=first,alimiter=limit=0.95[mix]")
fcs = ";".join(fc)
m = subprocess.run(["ffmpeg", "-hide_banner"] + inp + ["-filter_complex", fcs + ";[mix]loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json[o]", "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):])
ln = f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", fcs + f";[mix]{ln},aresample=48000[o]", "-map", "[o]", "-t", f"{DUR:.3f}", "-c:a", "pcm_s16le", "assets/audio/mix.wav"], check=True)
# loudnorm linéaire reste sous la cible quand les crêtes le brident : gain complémentaire + limiteur à -1.5 dBTP
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "assets/audio/mix.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
if I < -16.3:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "assets/audio/mix.wav", "-af", f"volume={-16 - I + 0.1:.2f}dB,alimiter=limit=0.84:level=false,aresample=48000", "-c:a", "pcm_s16le", "assets/audio/mix-tmp.wav"], check=True)
    os.replace("assets/audio/mix-tmp.wav", "assets/audio/mix.wav")
print(f"mix {DUR:.2f} s, bascule musique à {XF:.2f} s")
