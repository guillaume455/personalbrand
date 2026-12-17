#!/usr/bin/env python3
"""Mixage du reel « voitures qui ont sauvé leur marque, ép. 2 » : voix montée + beat tendu à -18 dB sous la voix (sidechain),
coupé net pendant le silence d'avant « Et la dernière… » (coup sourd à la place du freinage, absent de la banque de sons),
qui reprend sur Volkswagen et monte sur l'abonnement, puis bruitages calés sur les mots et loudnorm -16 LUFS -> assets/audio/mix.wav.
Musique (licence Envato, hors dépôt) : assets/music/tendu.mp3 (banque/musiques/running-night.mp3).
Bruitages : ../.claude/skills/media-use/audio/assets/sfx/."""
import re, os, json, subprocess
T = json.load(open("timings.json", encoding="utf-8")); WORDS = T["words"]; VEND = T["voice_end"]; DUR = VEND + 2.2   # END_HOLD de reel.html
S0 = lambda s: next(w for w in WORDS if w["s"] == s)["start"]
S1 = lambda s: [w for w in WORDS if w["s"] == s][-1]["end"]
A = lambda s: S0(s) - 0.12
norm = lambda w: re.sub(r"^[^\wÀ-ÿ0-9]+", "", w.lower())
wf = lambda s, p: next(w for w in WORDS if w["s"] == s and norm(w["w"]).startswith(p))["start"]
SFX = "../.claude/skills/media-use/audio/assets/sfx/"
CUT, BACK, UP = S1(22) + 0.15, S0(24) - 0.10, S0(33)          # silence avant « Et la dernière », retour sur Volkswagen, montée finale
ev = []                                                        # (instant, fichier, gain, durée max ou None)
ev += [(A(0) + 0.05 + k * 0.25, "impact-bass-2.mp3", 0.22, 0.6) for k in range(4)]          # les 4 cases tombent
ev += [(wf(0, "jamais") - 0.1, "whoosh.mp3", 0.18, None)]                                 # la bâche tombe
ev += [(wf(1, "armée"), "impact-bass-2.mp3", 0.30, None), (A(1) + 0.15, "whoosh-short.mp3", 0.22, None)]
ev += [(wf(2, "bout"), "click.mp3", 0.40, None)]                                           # compteur 0/4 -> 1/4
for s in (3, 9, 14, 24):                                                                   # cartes de chapitre
    ev += [(A(s) - 0.10, "whoosh-cinematic.mp3", 0.22, 1.2), (A(s), "click.mp3", 0.40, None)]
ev += [(t - 0.05, "whoosh-short.mp3", 0.28, None) for t in (A(4), A(10), A(15), A(21), A(25) + 0.05)]   # dates qui tombent
ev += [(wf(4, "faillite"), "whoosh.mp3", 0.25, None)]                                      # flèche qui pique
ev += [(wf(5, "l'elise") - 0.35, "whoosh.mp3", 0.30, None), (wf(6, "730"), "chime.mp3", 0.16, 1.2)]
ev += [(A(7) + 0.1 + k * 0.14, "click-soft.mp3", 0.16, None) for k in range(5)]           # stylo : ELISA -> ELISE
ev += [(wf(8, "vendue"), "impact-bass-1.mp3", 0.32, None), (wf(10, "rachète"), "impact-bass-1.mp3", 0.35, None)]
ev += [(A(11) + 0.05, "whoosh-short.mp3", 0.22, None), (wf(11, "jaguar") - 0.3, "typing.mp3", 0.16, 0.6), (wf(11, "jaguar") + 0.55, "whoosh-short.mp3", 0.2, None)]
ev += [(A(12), "whoosh.mp3", 0.30, None), (wf(13, "tiers"), "impact-bass-2.mp3", 0.30, None)]
ev += [(wf(15, "audi") + 0.2, "impact-bass-1.mp3", 0.30, None), (A(16) + 0.05, "typing.mp3", 0.22, 1.5)]
ev += [(wf(17, "désobéit"), "impact-bass-2.mp3", 0.45, None)]
ev += [(A(18) + 0.1 + k * 0.25, "click-soft.mp3", 0.14, None) for k in range(5)]          # crayon sur le plan
ev += [(wf(19, "bâche") + 0.15, "whoosh.mp3", 0.30, None), (wf(20, "vert") - 0.05, "ping.mp3", 0.30, 0.8)]
ev += [(wf(21, "100"), "impact-bass-1.mp3", 0.32, None)]
ev += [(CUT, "impact-bass-1.mp3", 0.35, 0.5), (A(23) + 0.05, "typing.mp3", 0.10, 0.9), (wf(23, "plus") - 0.1, "riser.mp3", 0.08, 1.4)]
ev += [(A(25), "impact-bass-1.mp3", 0.40, None), (A(25), "whoosh-cinematic.mp3", 0.15, 1.5)]   # grondement
ev += [(wf(26, "britannique") - 0.1, "impact-bass-2.mp3", 0.35, None)]
ev += [(wf(27, "démanteler") + 0.04, "click.mp3", 0.50, None), (wf(27, "démanteler") + 0.04, "impact-bass-1.mp3", 0.25, None)]   # verrou
ev += [(wf(28, "20") - 0.06, "typing.mp3", 0.20, 0.5), (wf(28, "voitures") + 0.15, "impact-bass-2.mp3", 0.30, None)]
ev += [(wf(29, "coccinelle") - 0.1, "whoosh.mp3", 0.30, None), (wf(29, "coccinelle"), "sparkle.mp3", 0.14, None)]
t5 = wf(30, "millions") - 0.06                                                              # compteur 21 000 000
ev += [(t5 + k * 0.1, "click-soft.mp3", 0.22, None) for k in range(10)] + [(t5 + 1.0, "chime.mp3", 0.22, 1.5)]
ev += [(A(31), "whoosh-short.mp3", 0.2, None), (wf(32, "personne"), "impact-bass-2.mp3", 0.25, None)]
tab = wf(33, "abonne") - 0.06
ev += [(tab, "pop.mp3", 0.30, None), (tab + 0.9, "click.mp3", 0.50, None), (tab + 1.0, "sparkle.mp3", 0.15, None)]   # bouton S'ABONNER -> ABONNÉ
ev.sort()
inp = ["-i", "assets/audio/voix-montage.wav", "-i", "assets/music/tendu.mp3"] + sum((["-i", SFX + f] for _, f, _, _ in ev), [])
vol = f"if(between(t,{CUT:.3f},{BACK:.3f}),0,if(lt(t,{UP:.3f}),1,1+0.9*min(1,(t-{UP:.3f})/1.2)))"
fc = [f"[0]apad=whole_dur={DUR:.3f},asplit=2[v][vk]",
      f"[1]atrim=0:{DUR:.3f},asetpts=PTS-STARTPTS,volume=0.13,volume='{vol}':eval=frame,afade=t=out:st={DUR - 1.4:.3f}:d=1.4[m]",
      "[m][vk]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350[md]"]
labs = []
for i, (t, f, g, d) in enumerate(ev):
    tr = f"atrim=0:{d},afade=t=out:st={d - 0.15:.2f}:d=0.15," if d else ""
    fc.append(f"[{2 + i}]{tr}volume={g},adelay={max(0, int(t * 1000))}:all=1[s{i}]"); labs.append(f"[s{i}]")
fc.append(f"[v][md]{''.join(labs)}amix=inputs={2 + len(labs)}:normalize=0:duration=first,alimiter=limit=0.95[mix]")
fcs = ";".join(fc)
m = subprocess.run(["ffmpeg", "-hide_banner"] + inp + ["-filter_complex", fcs + ";[mix]loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json[o]", "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):])
ln = f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", fcs + f";[mix]{ln},aresample=48000[o]", "-map", "[o]", "-t", f"{DUR:.3f}", "-c:a", "pcm_s16le", "assets/audio/mix.wav"], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "assets/audio/mix.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
if I < -16.3:                                           # loudnorm linéaire bridé par les crêtes : gain complémentaire + limiteur
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "assets/audio/mix.wav", "-af", f"volume={-16 - I + 0.1:.2f}dB,alimiter=limit=0.84:level=false,aresample=48000", "-c:a", "pcm_s16le", "assets/audio/mix-tmp.wav"], check=True)
    os.replace("assets/audio/mix-tmp.wav", "assets/audio/mix.wav")
print(f"mix {DUR:.2f} s, {len(ev)} bruitages, silence musique {CUT:.2f} -> {BACK:.2f} s")
