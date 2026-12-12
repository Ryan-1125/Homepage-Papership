from pathlib import Path
from PIL import Image
import numpy as np,json,shutil
p=Path(__file__).parent
src=Path(r'C:\Users\Lenovo\.codex\generated_images\01a25ff5-41a4-7ed1-ac47-8772c560e53b\exec-f9d84ea2-3fee-47c9-a473-3bd3c39e771a.png')
shutil.copy2(src,p/'sources/talking.png')
pixels=np.array(Image.open(src).convert('RGBA'));mask=(pixels[:,:,0]>225)&(pixels[:,:,1]<65)&(pixels[:,:,2]<245);pixels[mask,3]=0
im=Image.fromarray(pixels);a=pixels[:,:,3];xs=np.where((a>128).sum(axis=0)>10)[0];groups=[];start=prev=int(xs[0])
for x in xs[1:]:
 if x-prev>8:groups.append((start,prev+1));start=int(x)
 prev=int(x)
groups.append((start,prev+1));assert len(groups)==4
boxes=[]
for l,r in groups:
 ys=np.where((a[:,l:r]>128).sum(axis=1)>4)[0];boxes.append((l,int(ys[0]),r,int(ys[-1])+1))
scale=384/max(b-t for l,t,r,b in boxes);assert scale<=1
sheet=Image.new('RGBA',(1536,416));folder=p/'frames/talking';folder.mkdir(exist_ok=True)
for n,(l,t,r,b) in enumerate(boxes):
 crop=im.crop((l,t,r,b));aa=np.array(crop)[:,:,3];feet=np.where((aa[int(crop.height*.8):]>128).sum(axis=0)>3)[0];cx=(int(feet[0])+int(feet[-1]))/2
 crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.LANCZOS);frame=Image.new('RGBA',(384,416));frame.alpha_composite(crop,(round(192-cx*scale),400-crop.height));frame.save(folder/f'{n:02}.png');sheet.alpha_composite(frame,(n*384,0))
sheet.save(p/'talking.png')
(p/'talking.json').write_text(json.dumps({'frames':4,'frameWidth':384,'frameHeight':416,'source':str(src),'scale':scale,'prompt':'Same character and waving pose, only mouth changes: closed smile, small open vowel, happy open mouth, round mouth. Transparent, consistent outlines and costume.'},indent=2),encoding='utf8')
