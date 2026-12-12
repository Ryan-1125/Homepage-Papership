import {greetingLines} from '../dialogue.js';
const previewRows={'idle':0,'run-right':1,'run-left':2,'wave':3,'jump':4,'failed':5,'waiting':6,'work':7,'review':8};
const previewRow=previewRows[new URLSearchParams(location.search).get('petAction')]??null;
const atlasURL=new URL('./spritesheet.png',import.meta.url).href;
const counts=[6,12,12,6,6,6,6,6,6,8,8];
export function createPet({parent=document.body,size=192,toggleButton=null}={}){
 const root=document.createElement('div');root.className='pp-pet';root.style.setProperty('--pet-size',`${size}px`);
 root.innerHTML='<div class="pp-pet__bubble" role="status" hidden></div><div class="pp-pet__motion"><button class="pp-pet__body" aria-label="Pinky：点击互动，按住拖动"><canvas class="pp-pet__image" width="192" height="208" aria-label="Pinky桌宠"></canvas></button></div><button class="pp-pet__hide" aria-label="隐藏Pinky">×</button>';
 const restore=toggleButton??document.createElement('button');if(!toggleButton){restore.className='pp-pet__restore';restore.textContent='唤回Pinky';restore.hidden=true;parent.append(restore)}else{root.querySelector('.pp-pet__hide').remove()}parent.append(root);
 const body=root.querySelector('.pp-pet__body'),canvas=root.querySelector('canvas'),ctx=canvas.getContext('2d'),bubble=root.querySelector('[role=status]'),atlas=new Image(),abort=new AbortController(),reduced=matchMedia('(prefers-reduced-motion: reduce)');
 let row=0,col=0,once=false,timer=0,gazeTimer=0,bubbleTimer=0,drag=null,disposed=false,loaded=false,lastFidget=0,custom=false,gazeRAF=0,pointer=null;
 const on=(el,name,fn)=>el.addEventListener(name,fn,{signal:abort.signal});
 function draw(r,c){if(!loaded||disposed)return;row=r;col=Math.max(0,Math.min(counts[r]-1,c));root.dataset.row=r;root.dataset.frame=col;ctx.clearRect(0,0,canvas.width,canvas.height);ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';ctx.drawImage(atlas,col*384,row*416,384,416,0,0,canvas.width,canvas.height)}
 function resizeCanvas(){const width=canvas.getBoundingClientRect().width;if(!width)return;const dpr=window.devicePixelRatio||1;const w=Math.round(width*dpr),h=Math.round(width*208/192*dpr);if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;if(speaking)drawTalk(talkFrame);else draw(row,col)}}
 const observer=new ResizeObserver(resizeCanvas);observer.observe(canvas);
 const talkAtlas=new Image();talkAtlas.src=new URL('./talking.png',import.meta.url).href;
 let speaking=false,talkTimer=0,talkFrame=0,lineIndex=0,mouthIndex=0;
 function drawTalk(c){if(!talkAtlas.complete||!talkAtlas.naturalWidth)return;talkFrame=c;root.dataset.frame=c;root.dataset.row='talk';ctx.clearRect(0,0,canvas.width,canvas.height);ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';ctx.drawImage(talkAtlas,c*384,0,384,416,0,0,canvas.width,canvas.height)}
 function stopSpeech(){speaking=false;clearTimeout(talkTimer);clearTimeout(bubbleTimer);bubble.hidden=true}
 function mouth(){if(!speaking||disposed||root.hidden||document.hidden)return;drawTalk([1,2,1,3,0][mouthIndex++%5]);talkTimer=setTimeout(mouth,125+Math.random()*70)}
 let nextBlink=performance.now()+5000+Math.random()*3000,lastReaction=-Infinity;
 const duration=r=>r===1||r===2?85:r===0?(col>=2&&col<=4?65:380):r===3?110:r===4?120:150;
 function play(r=previewRow??0,single=false){stopSpeech();clearTimeout(timer);clearTimeout(gazeTimer);once=single;col=0;root.dataset.state=r===0?'idle':'action';draw(r,0);if(loaded&&!root.hidden&&!document.hidden&&!reduced.matches)timer=setTimeout(step,duration(r))}
 function step(){if(disposed||root.hidden||document.hidden)return;if(drag){if(!drag.moved)return;if(performance.now()-drag.time>150){draw(0,0);reset()}else{const r=drag.direction;draw(r,row===r?(col+1)%counts[r]:0)}timer=setTimeout(step,85);return}if(once&&col===counts[row]-1){play();return}if(row===0&&Date.now()-lastFidget>11000){lastFidget=Date.now();play([6,7,8][Math.floor(Math.random()*3)],true);return}if(row===0){let next=col+1;if(col<2&&performance.now()<nextBlink)next=col===0?1:0;if(next>=counts[0]){next=0;nextBlink=performance.now()+5500+Math.random()*3500}draw(0,next)}else draw(row,(col+1)%counts[row]);timer=setTimeout(step,duration(row))}
 function say(text){stopSpeech();clearTimeout(timer);clearTimeout(gazeTimer);bubble.textContent=text;bubble.hidden=false;speaking=true;root.dataset.state='speaking';mouthIndex=0;if(reduced.matches)drawTalk(1);else mouth();bubbleTimer=setTimeout(()=>{drawTalk(0);stopSpeech();play()},Math.max(2600,Math.min(6500,text.length*130)))}
 function react(){if(performance.now()-lastReaction<1400){play();return}lastReaction=performance.now();const lines=greetingLines();say(lines[lineIndex++%lines.length])}
 function reset(){root.style.setProperty('--pet-lean','0deg')}
 function place(x,y){const b=root.getBoundingClientRect();root.style.left=`${Math.max(0,Math.min(innerWidth-b.width,x))}px`;root.style.top=`${Math.max(0,Math.min(innerHeight-b.height,y))}px`;root.style.bottom='auto'}
 on(body,'pointerdown',e=>{if(e.button!==0)return;stopSpeech();clearTimeout(timer);clearTimeout(gazeTimer);const b=root.getBoundingClientRect();drag={id:e.pointerId,x:e.clientX,y:e.clientY,left:b.left,top:b.top,moved:false,lastX:e.clientX,time:performance.now()};root.style.setProperty('--pet-grab-x',`${e.clientX-b.left}px`);root.style.setProperty('--pet-grab-y',`${e.clientY-b.top}px`);body.setPointerCapture(e.pointerId)});
 on(body,'pointermove',e=>{if(!drag||drag.id!==e.pointerId)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.hypot(dx,dy)>6){const first=!drag.moved;drag.moved=true;custom=true;root.dataset.state='drag';bubble.hidden=true;const delta=e.clientX-drag.lastX;if(Math.abs(delta)>1)drag.direction=delta>0?1:2;drag.direction??=1;if(first||row!==drag.direction)draw(drag.direction,0);if(first&&!reduced.matches)timer=setTimeout(step,85);place(drag.left+dx,drag.top+dy);const now=performance.now();if(!reduced.matches)root.style.setProperty('--pet-lean',`${Math.max(-9,Math.min(9,-6*delta/Math.max(12,now-drag.time)))}deg`);drag.lastX=e.clientX;drag.time=now}});
 function release(e){if(!drag||e.pointerId!==drag.id)return;const moved=drag.moved;drag=null;reset();if(body.hasPointerCapture(e.pointerId))body.releasePointerCapture(e.pointerId);if(moved||e.type!=='pointerup')play();else react()}
 on(body,'pointerup',release);on(body,'pointercancel',release);on(body,'lostpointercapture',()=>{if(drag){drag=null;reset();play()}});on(body,'click',e=>{if(e.detail===0)react()});
 function follow(){gazeRAF=0;if(speaking||previewRow!==null||!pointer||!loaded||drag||root.hidden||document.hidden||reduced.matches)return;const b=root.getBoundingClientRect(),dx=pointer.x-b.left-b.width/2,dy=pointer.y-b.top-b.height*.35;if(Math.hypot(dx,dy)<10)return;clearTimeout(timer);clearTimeout(gazeTimer);once=false;const direction=Math.round((Math.atan2(dx,-dy)+Math.PI*2)%(Math.PI*2)/(Math.PI/8))%16;const r=9+Math.floor(direction/8),c=direction%8;if(row!==r||col!==c)draw(r,c);root.dataset.state='look';gazeTimer=setTimeout(()=>play(),1600)}
 on(window,'pointermove',e=>{if(e.pointerType==='touch'||drag)return;pointer={x:e.clientX,y:e.clientY};if(!gazeRAF)gazeRAF=requestAnimationFrame(follow)});
 function visible(show){stopSpeech();clearTimeout(timer);clearTimeout(gazeTimer);clearTimeout(bubbleTimer);bubble.hidden=true;drag=null;reset();root.hidden=!show;if(!toggleButton)restore.hidden=show;else{restore.setAttribute('aria-pressed',String(show));restore.setAttribute('aria-label',show?'隐藏 Pinky':'唤回 Pinky')}if(show){custom=false;root.style.removeProperty('left');root.style.removeProperty('top');root.style.removeProperty('bottom');play();body.focus()}else restore.focus()}
 if(!toggleButton)on(root.querySelector('.pp-pet__hide'),'click',()=>visible(false));on(restore,'click',()=>visible(toggleButton?root.hidden:true));on(window,'resize',()=>{resizeCanvas();if(custom){const b=root.getBoundingClientRect();place(b.left,b.top)}});
 on(document,'visibilitychange',()=>{stopSpeech();clearTimeout(timer);clearTimeout(gazeTimer);drag=null;reset();root.classList.toggle('pp-pet--paused',document.hidden);if(!document.hidden)play()});on(reduced,'change',()=>play());
 atlas.onload=()=>{if(disposed)return;if(atlas.naturalWidth!==4608||atlas.naturalHeight!==4576){root.hidden=true;console.error('Pinky精灵图尺寸不符');return}loaded=true;lastFidget=Date.now();play()};atlas.onerror=()=>{root.hidden=true;console.error('Pinky精灵图加载失败')};atlas.src=atlasURL;
 return{show:()=>visible(true),hide:()=>visible(false),destroy(){stopSpeech();disposed=true;abort.abort();observer.disconnect();cancelAnimationFrame(gazeRAF);clearTimeout(timer);clearTimeout(gazeTimer);clearTimeout(bubbleTimer);atlas.onload=null;atlas.onerror=null;root.remove();if(!toggleButton)restore.remove()}};
}





