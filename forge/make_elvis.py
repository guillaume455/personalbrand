#!/usr/bin/env python3
"""Reel « la voiture guitare d'Elvis » : prépare les photos de banque/elvis (copie de programme-forge/visuels/elvis)
en plans verticaux 1080x1920 EN COULEUR dans banque/forge/el-<clé>.jpg, et la vidéo tournée autour de la voiture en
banque/forge/el-vid.mp4 (verticale, 30 i/s, sans son ; chaque plan y choisit son début).
Modes : rot (rotation, pour la vue de dessus), crop (cadrage vertical centré sur cx, zoom), fit (image entière en largeur x échelle, sur la même image floutée),
print (tirage à bord crème légèrement tourné, pour une image de petite définition). flou = zones à flouter (px source).
Usage : python3 forge/make_elvis.py   (depuis la racine du dépôt)"""
import os, subprocess
SRC, OUT = "banque/elvis", "banque/forge"
P = {
    "capot1": ("VOITURE ELVIS - BH-8.jpg", "crop", dict(cx=.5)),
    "flou": ("4efb1691-65fa-43ae-8c26-309763a97329.jpg", "crop", dict(cx=.5)),
    "flou-serre": ("4efb1691-65fa-43ae-8c26-309763a97329.jpg", "crop", dict(cx=.5, cy=.4, zoom=1.45)),
    "debout": ("VOITURE ELVIS - BH-12.jpg", "crop", dict(cx=.46)),
    "appuye": ("VOITURE ELVIS - BH-6.jpg", "crop", dict(cx=.45)),
    "hangar": ("1678294191547.jpg", "fit", dict(scale=1.7, cx=.6)),
    "camion1": ("1681217756639.jpg", "fit", dict(scale=1.7, cx=.62, flou=[(2230, 1260, 600, 160), (1430, 930, 300, 280)])),
    "camion2": ("1681217756652.jpg", "fit", dict(scale=1.6, cx=.4, flou=[(2790, 1320, 500, 170), (3740, 840, 260, 280), (4500, 520, 260, 280)])),
    "sol-34": ("1688388273978.jpg", "crop", dict(cx=.6)),
    "sol-ailerons": ("1688388273988.jpg", "crop", dict(cx=.42)),
    "sol-arriere": ("1688388273997.jpg", "crop", dict(cx=.38)),
    "sol-profil": ("1688388274024.jpg", "fit", dict(scale=1.05, cx=.5)),
    "d0300": ("DJI_0300.JPG", "rot", dict(x=2530, y=1640, angle=54.3, h=3560)),
    "d0290": ("DJI_0290.JPG", "crop", dict(cx=.6)),
    "d0287": ("DJI_0287.JPG", "fit", dict(scale=1.3, cx=.5)),
    "d0289": ("DJI_0289.JPG", "crop", dict(cx=.55)),
    "d0291": ("DJI_0291.JPG", "crop", dict(cx=.58)),
    "d0292": ("DJI_0292.JPG", "fit", dict(scale=1.1, cx=.5)),
    "d0293": ("DJI_0293.JPG", "crop", dict(cx=.62)),
    "d0295": ("DJI_0295.JPG", "crop", dict(cx=.68)),
    "d0306": ("DJI_0306.JPG", "crop", dict(cx=.4, cy=.62, zoom=1.7)),
    "d0308": ("DJI_0308.JPG", "crop", dict(cx=.5, zoom=1.1)),
    "musee": ("Elvis-Guitar-Car-dezerelvisrear-scaled.avif", "crop", dict(cx=.56)),
    "apres": ("images (1).jpg", "print", dict(x0=.28)),
}


def run(*a):
    subprocess.run(list(a), check=True)


def size(f):
    w, h = subprocess.run(["identify", "-format", "%w %h", f + "[0]"], capture_output=True, text=True, check=True).stdout.split()
    return int(w), int(h)


def blurred(src, flou):
    if not flou:
        return src
    tmp = f"/tmp/el-src-{os.getpid()}.png"
    cmd = ["convert", src]
    for x, y, w, h in flou:
        cmd += ["(", "+clone", "-crop", f"{w}x{h}+{x}+{y}", "-scale", "4%", "-scale", "2500%", "-blur", "0x6", ")",
                "-geometry", f"+{x}+{y}", "-composite"]
    run(*cmd, tmp)
    return tmp


def crop(src, out, cx=.5, cy=.5, zoom=1.0, flou=None):
    src = blurred(src, flou); W, H = size(src)
    ch = H / zoom; cw = ch * 9 / 16
    if cw > W:
        cw = W; ch = cw * 16 / 9
    x = min(max(0, cx * W - cw / 2), W - cw); y = min(max(0, cy * H - ch / 2), H - ch)
    run("convert", src, "-auto-orient", "-crop", f"{int(cw)}x{int(ch)}+{int(x)}+{int(y)}", "+repage", "-resize", "1080x1920!",
        "-quality", "90", out)


def fit(src, out, scale=1.0, cx=.5, cy=.47, flou=None):
    src = blurred(src, flou); W, H = size(src)
    fw = int(1080 * scale); fh = int(fw * H / W)
    left = int(540 - cx * fw); top = int(1920 * cy - fh / 2)
    run("convert", "(", src, "-auto-orient", "-resize", "1080x1920^", "-gravity", "center", "-extent", "1080x1920", "-blur", "0x28",
        "-modulate", "92,110", ")", "(", src, "-auto-orient", "-resize", f"{fw}x{fh}!", ")", "-gravity", "northwest",
        "-geometry", f"+{left}+{top}", "-composite", "-quality", "90", out)


def rot(src, out, x, y, angle, h):
    """vue de dessus : la guitare tournée à la verticale (pivot autour de x, y), bords complétés en miroir"""
    w = int(h * 9 / 16)
    run("convert", src, "-virtual-pixel", "mirror", "-set", "option:distort:viewport", f"{w}x{h}+0+0", "-distort", "SRT",
        f"{x},{y} 1 {angle} {w // 2},{h // 2}", "+repage", "-resize", "1080x1920!", "-quality", "90", out)


def print_(src, out, x0=0.0):
    W, H = size(src); w = int(W * (1 - x0))
    run("convert", "(", src, "-crop", f"{w}x{H}+{int(W * x0)}+0", "+repage", "-resize", "1080x1920^", "-gravity", "center", "-extent", "1080x1920",
        "-blur", "0x30", "-modulate", "90,110", ")",
        "(", src, "-crop", f"{w}x{H}+{int(W * x0)}+0", "+repage", "-resize", "880x", "-unsharp", "0x1", "-bordercolor", "#F8F6F3", "-border", "22",
        "-background", "none", "-rotate", "-2", "(", "+clone", "-background", "black", "-shadow", "60x24+0+18", ")", "+swap",
        "-background", "none", "-layers", "merge", "+repage", ")", "-gravity", "center", "-geometry", "+0-60", "-composite", "-quality", "92", out)


os.makedirs(OUT, exist_ok=True)
for k, (f, mode, kw) in P.items():
    out = f"{OUT}/el-{k}.jpg"
    if os.path.exists(out) and not os.environ.get("REDO"):
        continue
    {"crop": crop, "fit": fit, "print": print_, "rot": rot}[mode](f"{SRC}/{f}", out, **kw)
    print("el-" + k)
v = f"{OUT}/el-vid.mp4"
if not os.path.exists(v) or os.environ.get("REDO"):
    run("ffmpeg", "-v", "error", "-y", "-i", f"{SRC}/VID_20230630_160829.mp4", "-an", "-vf",
        "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", v)
    print("el-vid")
