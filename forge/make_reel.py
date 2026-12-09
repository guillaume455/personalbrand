#!/usr/bin/env python3
"""Create a series-1 FORGE reel project: python3 forge/make_reel.py <project> <spec name> <voice mp3>
Copies the « vendre sans acheter » project (charte, subtitles, signature, end card, export), puts the spec's text in
SCENES, its scenes through forge/gen_scene.py, and the voice in place. Run from the repository root."""
import os, re, shutil, subprocess, sys, importlib.util
proj, spec_name, voice = sys.argv[1:4]
spec = importlib.util.spec_from_file_location("spec", f"forge/specs/{spec_name}.py"); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
PATCH = len(sys.argv) > 4 and sys.argv[4] == "--patch"
if os.path.exists(proj) and not PATCH:
    raise SystemExit(f"{proj} exists")
if PATCH:
    shutil.copy("vendre-sans-acheter-forge/build.py", f"{proj}/build.py")
else:
  subprocess.run(f"mkdir {proj} && tar -C vendre-sans-acheter-forge --exclude=renders --exclude=snapshots --exclude=__pycache__ --exclude=cover "
               f"--exclude='assets/img/*' --exclude=LEGENDE.md -cf - . | tar -C {proj} -xf -", shell=True, check=True)
if not PATCH:
  os.makedirs(f"{proj}/assets/img", exist_ok=True)
  for src in S.IMAGES + ["vendre-sans-acheter-forge/assets/img/guillaume-forge.png"]:
      shutil.copy(src, f"{proj}/assets/img/")
  for f in ["voix-montage.wav", "voix-montage-mots.json", "mix.wav"]:
    p = f"{proj}/assets/audio/{f}"
    if os.path.exists(p): os.remove(p)
  shutil.copy(voice, f"{proj}/assets/audio/voix.mp3")
# media of the FORGE bank (banque/forge, made by forge/prep_media.py): a shot named without extension
BANK = "banque/forge"
for sc_ in S.SCENES:
    for shot in sc_.get("shots", []):
        k = shot[0]
        if "." in k:
            continue
        if os.path.exists(f"{BANK}/{k}.mp4"):
            os.makedirs(f"{proj}/assets/vid", exist_ok=True); shutil.copy(f"{BANK}/{k}.mp4", f"{proj}/assets/vid/")
        elif os.path.exists(f"{BANK}/{k}.jpg"):
            shutil.copy(f"{BANK}/{k}.jpg", f"{proj}/assets/img/")
        else:
            raise SystemExit(f"make_reel: {k} is not in {BANK} (run forge/prep_media.py)")
b = open(f"{proj}/build.py").read()
b = b.replace("css, st, hud, js, halo, sfx = mk()", "globals().update(CUR_W=W, CUR_DUR=dur)\n        css, st, hud, js, halo, sfx = mk()")
a, z = b.index("SCENES = ["), b.index("SPOKEN_SYL")
sc = "SCENES = [\n" + "".join(f' dict(id="{s["id"]}", name="{s["name"]}", window=({s["window"][0]}, {s["window"][1]}), chunks={s["chunks"]!r}),\n' for s in S.SCENES) + "]\n"
b = b[:a] + sc + b[z:]
b = re.sub(r"SPOKEN_SYL = \{[^}]*\}", lambda m: "SPOKEN_SYL = " + repr(dict(S.SPOKEN_SYL, guillaumeherbin=4)), b)
gen = open("forge/gen_scene.py").read()
specs = "GEN_SPECS = " + repr([{k: v for k, v in s.items() if k in ("id", "shots", "items", "sfx", "kind", "extra")} for s in S.SCENES]) + "\n"
builders = ("BUILDERS = [scene_07 if s.get('kind') == 'sig' else scene_08 if s.get('kind') == 'end' else gen(s) for s in GEN_SPECS]\n")
b = re.sub(r"BUILDERS = \[[^\]]*\]\n", lambda m: gen + "\n\n" + specs + builders, b)
open(f"{proj}/build.py", "w").write(b)
last = S.SCENES[-1]["id"]
subprocess.run(["sed", "-i", f's/END_CARD="[^"]*"/END_CARD="{last}"/', f"{proj}/assets/../assemble.sh"], check=True)
print("project", proj, "ready")
