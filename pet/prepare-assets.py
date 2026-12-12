"""Extract supplied preview poses; preserve source art, never synthesize poses."""
from PIL import Image, ImageFilter
from pathlib import Path
import json
src=Path(r'C:\Users\Lenovo\Pictures\steam娘\桌宠素材')
out=Path(__file__).parent/'assets'; out.mkdir(exist_ok=True)
sheet=Image.open(src/'预览.png').convert('RGB')
# Explicit source rectangles, excluding labels, UI borders and adjacent poses.
poses={
 'idle':[(322,284,433,474),(453,284,565,474),(584,284,696,474)],
 'walk':[(921,284,1036,474),(1071,284,1186,474),(1217,284,1335,474),(1364,284,1484,474)],
 'sleep':[(677,849,849,946)],
 'happy':[(1027,783,1164,947)]}
manifest={}
for state,rects in poses.items():
 manifest[state]=[]
 for n,box in enumerate(rects):
  im=sheet.crop(box).convert('RGBA'); p=im.load()
  # Flood only pale low-saturation background connected to crop boundary.
  w,h=im.size; seen=set(); stack=[(x,y) for x in range(w) for y in (0,h-1)]+[(x,y) for y in range(h) for x in (0,w-1)]
  while stack:
   x,y=stack.pop()
   if (x,y) in seen or not(0<=x<w and 0<=y<h):continue
   seen.add((x,y));r,g,b,a=p[x,y]
   if min(r,g,b)<164 or max(r,g,b)-min(r,g,b)>48:continue
   p[x,y]=(r,g,b,0)
   stack.extend(((x-1,y),(x+1,y),(x,y-1),(x,y+1)))
  # Fixed scale for all standing poses. Sleep retains its naturally low silhouette.
  scale=1.0
  canvas=Image.new('RGBA',(240,240));canvas.alpha_composite(im,((240-w)//2,220-h))
  name=f'{state}-{n}.png';canvas.save(out/name);manifest[state].append(name)
(out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
thumb=Image.new('RGB',(240*5,260*3),'#dce9e5')
i=0
for state,names in manifest.items():
 for name in names:
  im=Image.open(out/name);thumb.paste(im,((i%5)*240,(i//5)*260),im);i+=1
thumb.save(out/'contact-sheet.jpg')
