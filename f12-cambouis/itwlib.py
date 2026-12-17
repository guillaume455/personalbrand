"""Insertion de l'extrait sonore de Bourbon (itw.json, scène 13) entre les scènes 12 et 14 de la voix montée.
Utilisé par estimate.py (minutage provisoire) et build-voice.py (vraie voix)."""
import json, re, subprocess
PRE, POST = 0.15, 0.25          # silences autour de l'extrait

def insert(words):
    """words : mots de la voix off (sans la scène 13), temps montés. Renvoie (mots avec la scène 13, décalage, infos itw)."""
    I = json.load(open("itw.json", encoding="utf-8")); S = I["scene"]; D = I["a1"] - I["a0"]
    e = max(w["end"] for w in words if w["s"] == S - 1); n = min(w["start"] for w in words if w["s"] == S + 1)
    P = (e + n) / 2; ins = PRE + D + POST; t0 = P + PRE
    out = [w for w in words if w["s"] < S]
    out += [{"w": x["w"], "s": S, "i": i, "start": round(t0 + x["start"], 3), "end": round(t0 + x["end"], 3)} for i, x in enumerate(I["words"])]
    out += [{**w, "start": round(w["start"] + ins, 3), "end": round(w["end"] + ins, 3)} for w in words if w["s"] > S]
    return out, ins, {"at": round(P, 3), "t0": round(t0, 3), "a0": I["a0"], "a1": I["a1"], "src": I["src"], "scene": S}

def lufs(path, extra=()):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *extra, "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])

def splice(voice, out, info):
    """Coupe la voix montée à info['at'] et y insère l'extrait (niveau aligné sur la voix, -1.5 dB : sa prise est plus dense)."""
    gain = -1.5 + lufs(voice) - lufs(info["src"], ("-ss", str(info["a0"]), "-t", str(info["a1"] - info["a0"])))
    D = info["a1"] - info["a0"]; P = info["at"]
    g = (f"[0]atrim=0:{P:.3f},asetpts=PTS-STARTPTS[a];[0]atrim={P:.3f},asetpts=PTS-STARTPTS[c];"
         f"[1]atrim={info['a0']:.3f}:{info['a1']:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=mono,volume={gain:.2f}dB,"
         f"afade=t=in:d=0.03,afade=t=out:st={D - 0.08:.3f}:d=0.08,adelay={int(PRE * 1000)}:all=1,apad=pad_dur={POST:.3f}[b];[a][b][c]concat=n=3:v=0:a=1[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-i", info["src"], "-filter_complex", g, "-map", "[o]", "-ar", "48000", "-ac", "1", out], check=True)
    return gain
