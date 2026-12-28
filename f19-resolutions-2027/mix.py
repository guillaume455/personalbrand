import subprocess, numpy as np, sys
A='/home/user/personalbrand/f19-resolutions-2027/assets/audio/'; SR=48000; D=19.0
def load(f, ss=0, dur=None):
    cmd=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(dur)] if dur else [])+['-i',A+f,'-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def fade(x, fi=0.01, fo=0.05):
    n=len(x); a=int(fi*SR); b=int(fo*SR)
    if a: x[:a]*=np.linspace(0,1,a)[:,None]
    if b: x[-b:]*=np.linspace(1,0,b)[:,None]
    return x
def norm(x, peak_db):  # normalise le pic
    return x*(10**(peak_db/20)/max(1e-6,np.abs(x).max()))
out=np.zeros((int(D*SR)+SR,2),np.float32)
def put(t, x, pan=0.0):
    i=int(t*SR); x=x.copy(); x[:,0]*=1-max(0,pan); x[:,1]*=1+min(0,pan)
    out[i:i+len(x)]+=x[:len(out)-i]
tear={4.0:'bsb-3239.mp3',7.1:'bsb-3241.mp3'}
flip=[(1.5,0.7),(6.5,0.7),(12.2,0.7)]   # tournes de pages dans 1250
# 2025 : la feuille tombe sur la table
put(0.62, fade(norm(load('bsb-1250.mp3',*flip[0]),-14),0.02,0.2))
put(0.55, fade(norm(load('whoosh.wav'),-24),0.01,0.2))
# écriture des 5 lignes (feutre)
def scribble(t, dur, db, src_ss): put(t, fade(norm(load('bsb-1426.mp3',src_ss,dur),db),0.02,0.06), 0.1)
for i in range(5): scribble(1.20+0.30*i, 0.26, -22, 3.0+i*0.7)
for k,(Y,land,l0) in enumerate([(4.0,5.25,5.35),(7.1,8.35,8.45)]):
    put(Y+0.05, fade(norm(load(tear[Y]),-9),0.005,0.15))          # la feuille est arrachée / part sur la pile
    put(Y+0.0, fade(norm(load('impact-sub.wav'),-17),0.005,0.2))  # le coup de l'année qui passe
    put(Y+0.64, fade(norm(load('click.wav'),-12),0.002,0.05))     # le chiffre bascule
    put(land-0.28, fade(norm(load('bsb-1250.mp3',*flip[k+1]),-13),0.02,0.2))  # nouvelle feuille
    scribble(l0, 0.8, -23, 9.0+k*4)
# la coche au marqueur
put(10.78, fade(norm(load('click.wav'),-22),0.002,0.05))           # le marqueur se pose
put(11.22, fade(norm(load('bsb-1426.mp3',17.0,0.62),-10),0.01,0.1), -0.1)
# sortie de la feuille, carton final
put(12.95, fade(norm(load('whoosh.wav'),-12),0.01,0.2))
put(13.35, fade(norm(load('impact-sweep.wav'),-8),0.005,0.3))
put(13.35, fade(norm(load('impact-sub.wav'),-10),0.005,0.3))
for t in (14.65, 15.25): put(t, fade(norm(load('click.wav'),-20),0.002,0.05))
out=out[:int(D*SR)]
out[-int(0.6*SR):]*=np.linspace(1,0,int(0.6*SR))[:,None]
out=np.clip(out,-0.98,0.98)
open(sys.argv[1],'wb').write(out.astype(np.float32).tobytes())
