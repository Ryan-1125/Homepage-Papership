"""Register generated poses using detected alpha bounds; one shared scale."""
from PIL import Image
from pathlib import Path
import json
import numpy as np
root=Path(__file__).parent
source=Path(r'C:\Users\Lenovo\.codex\generated_images\01a25ff5-41a4-7ed1-ac47-8772c560e53b\exec-c435353c-e603-4b9a-9f11-6cb1e11e224b.png')
im=Image.open(source).convert('RGBA');a=np.array(im)[:,:,3]
cols=np.where((a>100).sum(axis=0)>20)[0];groups=[]
start=prev=int(cols[0])
for x in cols[1:]:
 if x-prev>25:groups.append((start,prev+1));start=int(x)
 prev=int(x)
groups.append((start,prev+1))
assert len(groups)==5,groups
names=['look-left','look-right','hat-raise','hat-touch','hat-lower'];boxes=[]
for l,r in groups:
 rows=np.where((a[:,l:r]>100).sum(axis=1)>8)[0]
 boxes.append((l,int(rows[0]),r,int(rows[-1])+1))
scale=min(320/max(r-l for l,t,r,b in boxes),570/max(b-t for l,t,r,b in boxes))
metadata=[]
for name,(l,t,r,b) in zip(names,boxes):
 # Register by bottom of shoes and center of lower-body silhouette.
 feet=np.where((a[b-80:b,l:r]>100).sum(axis=0)>5)[0]
 center=l+(int(feet[0])+int(feet[-1]))/2
 x=180-round((center-l)*scale);y=585-round((b-t)*scale)
 pose=im.crop((l,t,r,b));pose=pose.resize((round(pose.width*scale),round(pose.height*scale)),Image.Resampling.LANCZOS)
 canvas=Image.new('RGBA',(360,600));canvas.alpha_composite(pose,(x,y));canvas.save(root/'assets'/f'{name}.png')
 metadata.append(dict(name=name,source_box=[l,t,r,b],scale=scale,offset=[x,y],baseline=585))
(root/'assets/idle-registration.json').write_text(json.dumps(metadata,indent=2),encoding='utf8')
im.save(root/'assets/idle-source.png')
contact=Image.new('RGB',(1800,600),'#dad6e3')
for i,name in enumerate(names):
 pose=Image.open(root/'assets'/f'{name}.png');contact.paste(pose,(i*360,0),pose)
contact.save(root/'assets/idle-contact.jpg')

