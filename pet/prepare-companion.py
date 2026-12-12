"""Deterministic source extraction: remove border-connected paper only."""
from PIL import Image
from pathlib import Path
from collections import deque
src=Path(r'C:\Users\Lenovo\Pictures\steam娘\桌宠素材\挥手的猫耳帽双辫女孩.png')
im=Image.open(src).convert('RGBA');w,h=im.size;p=im.load()
seen=bytearray(w*h);q=deque([(x,0) for x in range(w)]+[(x,h-1) for x in range(w)]+[(0,y) for y in range(h)]+[(w-1,y) for y in range(h)])
while q:
 x,y=q.popleft()
 if not(0<=x<w and 0<=y<h) or seen[y*w+x]:continue
 seen[y*w+x]=1;r,g,b,a=p[x,y]
 if min(r,g,b)<224 or max(r,g,b)-min(r,g,b)>24:continue
 p[x,y]=(r,g,b,0)
 q.extend(((x-1,y),(x+1,y),(x,y-1),(x,y+1)))
im=im.crop(im.getbbox());im.thumbnail((480,600),Image.Resampling.LANCZOS)
im.save(Path(__file__).parent/'assets/companion.png')
