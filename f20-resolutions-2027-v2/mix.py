# Bande-son de la V2, synchronisée sur l'image : les instants viennent de window.CUES (reel.html),
# exportés par `node render.mjs --cues cues.json`. Changer un timing dans reel.html déplace le son avec.
# Usage : python3 mix.py cues.json sortie.wav    (puis loudnorm -16 LUFS dans render.sh)
# Chaque son : fichier dans assets/audio/, début et durée de l'extrait (None = tout), niveau crête en dB, panoramique.
import subprocess, json, sys, numpy as np
A = 'assets/audio/'; SR = 48000
SONS = {
    'ouverture':       [('impact-sub.wav', 0, None, -16)],
    'tic':             [('bsb-0007.mp3', 0.25, 0.22, -24)],           # vraie horloge (CC0)
    'tac':             [('bsb-0007.mp3', 1.25, 0.22, -25)],
    'annee':           [('impact-sub.wav', 0, None, -17)],
    'arrache':         [('bsb-3239.mp3', 0, None, -10)],
    'chiffre':         [('click.wav', 0, None, -13)],
    'papier':          [('bsb-1250.mp3', 1.5, 0.7, -14)],
    'ecriture':        [('bsb-1426.mp3', 3.0, 1.1, -21)],
    'ecriture_rapide': [('bsb-1426.mp3', 9.0, 0.55, -21)],
    'stylo_pose':      [('bsb-0613.mp3', 0.28, 0.25, -20)],
    'rupture':         [('impact-sub.wav', 0, None, -12)],
    'coche':           [('bsb-1426.mp3', 17.0, 0.5, -9)],
    'validation':      [('bsb-0613.mp3', 1.22, 0.25, -11), ('impact-sweep.wav', 0, None, -20)],
    'sortie':          [('whoosh.wav', 0, None, -12)],
    'impact':          [('impact-sub.wav', 0, None, -8), ('impact-sweep.wav', 0, None, -12)],
    'bouton':          [('click.wav', 0, None, -18)],
}
DUREE = 15.0
cache = {}
def load(f, ss, dur):
    k = (f, ss, dur)
    if k not in cache:
        cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(dur)] if dur else []) + ['-i', A + f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
        x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
        a, b = int(0.004 * SR), int(min(0.08, len(x) / SR / 3) * SR)
        x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]
        cache[k] = x / max(1e-6, np.abs(x).max())
    return cache[k]
out = np.zeros((int(DUREE * SR) + SR, 2), np.float32)
for c in json.load(open(sys.argv[1])):
    for f, ss, dur, db in SONS[c['s']]:
        x = load(f, ss, dur) * 10 ** (db / 20); i = int(c['t'] * SR)
        out[i:i + len(x)] += x[:len(out) - i]
out = out[:int(DUREE * SR)]
# Musique optionnelle (MUSIQUE=fichier, MUSIQUE_DEBUT=secondes) : sous les bruitages, coupée net à la coche, relancée sur la chute.
import os
if os.environ.get('MUSIQUE'):
    cmd = ['ffmpeg', '-v', 'error', '-ss', os.environ.get('MUSIQUE_DEBUT', '0'), '-t', str(DUREE), '-i', os.environ['MUSIQUE'], '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    m = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()[:len(out)]
    m = m / max(1e-6, np.abs(m).max()) * 10 ** (float(os.environ.get('MUSIQUE_DB', '-11')) / 20)
    T = {c['s']: c['t'] for c in json.load(open(sys.argv[1]))}
    tt = np.arange(len(m)) / SR
    env = np.ones(len(m), np.float32)
    env[:int(0.03 * SR)] = np.linspace(0, 1, int(0.03 * SR))
    cut, back = T['rupture'], T['impact']
    env[(tt >= cut) & (tt < back)] = 0.04                                   # silence quasi total : la rupture
    k = (tt >= cut - 0.04) & (tt < cut); env[k] = np.linspace(1, 0.04, k.sum())
    k = (tt >= back) & (tt < back + 0.03); env[k] = np.linspace(0.04, 1, k.sum())
    out[:len(m)] += m * env[:, None]
n = int(0.5 * SR); out[-n:] *= np.linspace(1, 0, n)[:, None]
raw = np.clip(out, -0.98, 0.98).astype(np.float32).tobytes()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', str(SR), sys.argv[2]], input=raw, check=True)
