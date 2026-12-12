"""Assemble generated pixels only; do not redraw or interpolate poses."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
import json, shutil, hashlib
ROOT=Path(__file__).parent
W,H=384,416
ROWS=[('idle',6),('run-right',12),('run-left',12),('wave',6),('jump',6),('failed',6),('waiting',6),('work',6),('review',6),('look-a',8),('look-b',8)]

def bounds(im,expected):
 a=np.asarray(im)[:,:,3]
 active=np.where((a>128).sum(axis=0)>max(5,im.height*.012))[0]
 groups=[];start=prev=int(active[0])
 for x in active[1:]:
  if x-prev>5:groups.append((start,prev+1));start=int(x)
  prev=int(x)
 groups.append((start,prev+1))
 # Remove tiny detached specks; never silently slice a joined source into cells.
 groups=[(l,r) for l,r in groups if r-l>im.width/expected*.25]
 if len(groups)!=expected:raise ValueError(f'Expected {expected} distinct poses, got {groups}')
 boxes=[]
 for l,r in groups:
  ys=np.where((a[:,l:r]>128).sum(axis=1)>4)[0]
  boxes.append((max(0,l-2),max(0,int(ys[0])-2),min(im.width,r+2),min(im.height,int(ys[-1])+3)))
 return boxes

jobs=json.loads((ROOT/'jobs.json').read_text('utf8'))
allframes={};reports=[]
for row,count in ROWS:
 names=[row] if not row.startswith('run-') else [row+'-'+str(i) for i in range(3)]
 sourceposes=[]
 for name in names:
  source=Path(jobs[name]['path']);dest=ROOT/'sources'/f'{name}.png'
  shutil.copy2(source,dest)
  image=Image.open(dest).convert('RGBA')
  pixels=np.array(image)
  # Remove saturated red/magenta transparency-key residue; not the pink hair palette.
  residue=(pixels[:,:,0]>225)&(pixels[:,:,1]<65)&(pixels[:,:,2]<245)
  pixels[residue,3]=0
  pixels[pixels[:,:,3]<10,3]=0
  image=Image.fromarray(pixels)
  boxes=bounds(image,4 if row.startswith('run-') else count)
  sourceposes.append((image,boxes))
 result=[]
 for image,boxes in sourceposes:
  # Shared scale for each entire strip, including its motion; never per-pose scaling.
  height=max(b-t for l,t,r,b in boxes)
  scale=min(360/max(r-l for l,t,r,b in boxes),384/height)
  if scale>1:raise ValueError(f'{row}: insufficient native source resolution')
  baseline=max(b for l,t,r,b in boxes)
  if row=='jump' or row.startswith('run-'):
   scale=min(scale,384/(baseline-min(t for l,t,r,b in boxes)))
  for l,t,r,b in boxes:
   crop=image.crop((l,t,r,b));a=np.asarray(crop)[:,:,3]
   # Lock the lower-body center. Running flight keeps horizontal root at silhouette center.
   xs=np.where((a[int(crop.height*.8):]>128).sum(axis=0)>3)[0]
   cx=(float(xs[0])+float(xs[-1]))/2 if len(xs) else crop.width/2
   if row.startswith('run-'):cx=crop.width/2
   bottom=400-round((baseline-b)*scale) if row=='jump' or row.startswith('run-') else 400
   crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.LANCZOS)
   x=round(W/2-cx*scale);y=bottom-crop.height
   if x<0 or x+crop.width>W:x=(W-crop.width)//2
   if y<0 or y+crop.height>H:raise ValueError(f'{row}: clipped vertical bounds')
   canvas=Image.new('RGBA',(W,H));canvas.alpha_composite(crop,(x,y))
   result.append(canvas)
   reports.append(dict(row=row,frame=len(result)-1,source_box=[l,t,r,b],scale=scale,offset=[x,y],baseline=bottom))
 assert len(result)==count
 folder=ROOT/'frames'/row;folder.mkdir(exist_ok=True)
 for i,frame in enumerate(result):frame.save(folder/f'{i:02}.png')
 allframes[row]=result

atlas=Image.new('RGBA',(12*W,len(ROWS)*H))
contact=Image.new('RGB',(12*192,len(ROWS)*228),'#e9e6ef');draw=ImageDraw.Draw(contact)
for rowindex,(name,count) in enumerate(ROWS):
 for i,frame in enumerate(allframes[name]):
  atlas.alpha_composite(frame,(i*W,rowindex*H))
  small=frame.resize((192,208),Image.Resampling.LANCZOS)
  contact.paste(small,(i*192,rowindex*228+20),small)
 draw.text((4,rowindex*228+3),name,fill='#44364b')
 gifframes=allframes[name]
 # Palette conversion is for motion review only; runtime atlas keeps full RGBA.
 gifframes[0].save(ROOT/f'{name}.webp',save_all=True,append_images=gifframes[1:],duration=85 if name.startswith('run-') else 150,loop=0,lossless=True)
atlas.save(ROOT/'spritesheet.png',optimize=True)
contact.save(ROOT/'contact-sheet.jpg',quality=95)
(ROOT/'registration.json').write_text(json.dumps(reports,indent=2),encoding='utf8')
manifest=dict(status='candidate',frameWidth=W,frameHeight=H,columns=12,rows=11,counts=[n for _,n in ROWS],rowNames=[n for n,_ in ROWS],sha256=hashlib.sha256((ROOT/'spritesheet.png').read_bytes()).hexdigest(),originalDesktopAssetsModified=False)
(ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
print(json.dumps(manifest,indent=2))
