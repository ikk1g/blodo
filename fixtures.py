from pathlib import Path
import math,struct,zlib
from PIL import Image
from io import BytesIO
s=Path('before/tools/tests/demo.py').read_text()
exec(s[s.index('def png('):s.index('def ring(')])
colors=[(255,83,60),(50,189,228),(254,168,45),(153,103,251)]
for j,color in enumerate(colors):
 im=Image.open(BytesIO(dusk(1200,800,color,.30+.12*j)))
 im.save(f'{j}.jpg',quality=90)
for case in ['Albums','Empty','Photos']:
 for i in range(8 if case=='Albums' else 200):
  name=['Amber','Blue hour','Coast','Dusk','Empty','Hills','Sky','Sunsets'][i] if case=='Albums' else f'Album {i:03}'
  p=Path(case,name);p.mkdir(exist_ok=True,parents=True)
  for k in range([1,2,3,4,0,1,2,4][i] if case=='Albums' else (4 if case=='Photos' else 0)):
   (p/f'{k}.jpg').write_bytes(Path(f'{(i+k+2)%4}.jpg').read_bytes())
