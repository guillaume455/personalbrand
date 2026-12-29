# bash apercu.sh <carrousel> : rend les slides puis une planche d'aperçu
set -e
C=$1; node render.mjs $C >/dev/null
python3 - "$C" <<'PY'
import sys, glob
from PIL import Image
c=sys.argv[1]; d=f'../exports/carrousels/{c}'
fs=sorted(glob.glob(f'{d}/{c}_*.png'))
ims=[Image.open(f).convert('RGB').resize((540,675)) for f in fs]
s=Image.new('RGB',(540*5,675*((len(ims)+4)//5)),'#222')
for k,im in enumerate(ims): s.paste(im,((k%5)*540,(k//5)*675))
s.save(f'{d}/apercu-{c}.jpg',quality=88)
for f in fs: Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=95,subsampling=0)
PY
