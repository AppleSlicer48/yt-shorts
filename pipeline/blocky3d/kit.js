import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
export {T};
export const W=1080,H=1920;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,k)=>a+(b-a)*k, ss=x=>{x=cl(x);return x*x*(3-2*x)};
export const eo=x=>1-Math.pow(1-cl(x),3), eio=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
export const back=(x,s=1.9)=>{x=cl(x);return 1+(s+1)*Math.pow(x-1,3)+s*Math.pow(x-1,2)};
export const rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
export const mix3=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k));
const geoC={};
export function rbox(w,h,d,r=.05,seg=2){const k=[w,h,d,r,seg].map(v=>v.toFixed(3)).join();return geoC[k]||(geoC[k]=new RoundedBoxGeometry(w,h,d,seg,Math.min(r,w/2.01,h/2.01,d/2.01)))}
const matC={};
export function mat(c,o={}){const k=c+JSON.stringify(o);return matC[k]||(matC[k]=new T.MeshStandardMaterial({color:c,roughness:.5,metalness:0,...o}))}
export function mesh(g,m,x=0,y=0,z=0,sh=true){const q=new T.Mesh(g,m);q.position.set(x,y,z);q.castShadow=q.receiveShadow=sh;return q}
export function ctex(w,h,fn,rep){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;if(rep){t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(...rep)}return t}
// ---- merged static set builder
export class B{constructor(){this.g=[]}
 add(g,c,x=0,y=0,z=0,o={}){let q=g.index?g.toNonIndexed():g.clone();for(const n of Object.keys(q.attributes))if(!['position','normal'].includes(n))q.deleteAttribute(n);
  const m=new T.Matrix4().compose(new T.Vector3(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(o.rx||0,o.ry||0,o.rz||0)),new T.Vector3(o.sx||1,o.sy||1,o.sz||1));q.applyMatrix4(m);
  const col=new T.Color(c),n=q.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++){a[i*3]=col.r;a[i*3+1]=col.g;a[i*3+2]=col.b}q.setAttribute('color',new T.BufferAttribute(a,3));this.g.push(q);return this}
 box(w,h,d,c,x,y,z,o={}){return this.add(rbox(w,h,d,o.r??.04,o.seg??1),c,x,y,z,o)}
 cyl(a,b,h,c,x,y,z,o={}){return this.add(new T.CylinderGeometry(a,b,h,o.seg||18),c,x,y,z,o)}
 sph(r,c,x,y,z,o={}){return this.add(new T.SphereGeometry(r,o.seg||16,o.seg||12),c,x,y,z,o)}
 cone(r,h,c,x,y,z,o={}){return this.add(new T.ConeGeometry(r,h,o.seg||10),c,x,y,z,o)}
 build(o={}){const m=new T.Mesh(mergeGeometries(this.g),new T.MeshStandardMaterial({vertexColors:true,roughness:.6}));m.castShadow=o.cast??true;m.receiveShadow=true;this.g=[];return m}}
export const glow=(c,k=1)=>{const m=new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(k)});return m};
export function plane(w,h,m,x,y,z,rx=0,ry=0,rz=0,recv=true){const p=new T.Mesh(new T.PlaneGeometry(w,h),m);p.position.set(x,y,z);p.rotation.set(rx,ry,rz);p.receiveShadow=recv;return p}
export function sign(lines,w,h,o={}){const s=o.res||160;const t=ctex(Math.round(w*s),Math.round(h*s),(c,a,b)=>{if(o.bg){c.fillStyle=o.bg;c.fillRect(0,0,a,b)}if(o.border){c.strokeStyle=o.border;c.lineWidth=s*.05;c.strokeRect(s*.05,s*.05,a-s*.1,b-s*.1)}
  c.textAlign='center';c.textBaseline='middle';const L=[].concat(lines);const fs=(o.fs||.62)*b/L.length;L.forEach((l,i)=>{let f=fs;c.font=`${o.wt||900} ${f}px ${o.font||'Mont'}`;const m=c.measureText(l).width;if(m>a*.88){f*=a*.88/m;c.font=`${o.wt||900} ${f}px ${o.font||'Mont'}`}c.fillStyle=o.fg||'#fff';c.fillText(l,a/2,b*(i+.52)/L.length)})});
  const m=new T.MeshStandardMaterial({map:t,roughness:.6,transparent:!o.bg,emissive:o.em?'#fff':'#000',emissiveMap:o.em?t:null,emissiveIntensity:o.em||0});return m}
// ---- floors and walls
export const TX={wood:(a='#c98f5a',b='#b97d4a')=>ctex(512,512,(c)=>{for(let i=0;i<8;i++){c.fillStyle=i%2?a:b;c.fillRect(0,i*64,512,64);c.fillStyle='rgba(60,30,10,.28)';c.fillRect(0,i*64,512,3);c.fillRect((i*173)%512,i*64,3,64);for(let k=0;k<5;k++){c.fillStyle='rgba(90,50,20,.10)';c.fillRect((i*97+k*131)%512,i*64+8+k*11,110,2)}}},[2,1.5]),
 tile:(a='#f4f1ea',b='#d9e4e6')=>ctex(256,256,c=>{for(let i=0;i<4;i++){c.fillStyle=(i%2)^(i>>1)?a:b;c.fillRect((i%2)*128,(i>>1)*128,128,128)}c.strokeStyle='rgba(0,0,0,.10)';c.lineWidth=4;c.strokeRect(0,0,128,128);c.strokeRect(128,128,128,128)},[4,4]),
 stripe:(a,b)=>ctex(256,64,c=>{c.fillStyle=a;c.fillRect(0,0,256,64);c.fillStyle=b;for(let i=0;i<4;i++)c.fillRect(i*64,0,32,64)},[3,1]),
 dots:(a,b)=>ctex(128,128,c=>{c.fillStyle=a;c.fillRect(0,0,128,128);c.fillStyle=b;for(const[x,y]of[[32,32],[96,96]]){c.beginPath();c.arc(x,y,12,0,7);c.fill()}},[6,3]),
 plain:a=>ctex(8,8,c=>{c.fillStyle=a;c.fillRect(0,0,8,8)}),
 carpet:(a,b,e)=>ctex(256,256,c=>{c.fillStyle=a;c.fillRect(0,0,256,256);c.fillStyle=b;for(let i=0;i<4;i++){c.save();c.translate((i%2)*128+64,(i>>1)*128+64);c.rotate(.785);c.fillRect(-34,-34,68,68);c.fillStyle=e;c.fillRect(-16,-16,32,32);c.restore();c.fillStyle=b}},[2,8])};
export function room(g,w,h,d,o={}){const k=o.y||0;const M=(t)=>new T.MeshStandardMaterial({map:t,roughness:.75});
 const fl=plane(w,d,M(o.floor||TX.wood()),o.x||0,k,-d/2,-Math.PI/2);g.add(fl);const wl=o.wall||TX.plain('#ffe2b8');
 g.add(plane(w,h,M(wl),o.x||0,k+h/2,-d));const a=plane(d,h,M(o.side||wl),(o.x||0)-w/2,k+h/2,-d/2,0,Math.PI/2),b=plane(d,h,M(o.side||wl),(o.x||0)+w/2,k+h/2,-d/2,0,-Math.PI/2);g.add(a,b);
 if(o.ceil!==0)g.add(plane(w,d,M(TX.plain(o.ceil||'#fff7ea')),o.x||0,k+h,-d/2,Math.PI/2));
 const s=new B();s.box(w,.16,.06,'#fffaf0',o.x||0,k+.08,-d+.03);s.box(.06,.16,d,'#fffaf0',(o.x||0)-w/2+.03,k+.08,-d/2);s.box(.06,.16,d,'#fffaf0',(o.x||0)+w/2-.03,k+.08,-d/2);g.add(s.build({cast:false}))}
// ---- faces
function eye(c,x,y,rx,ry,f,side){const e=f.eye||'open';c.save();c.translate(x,y);
 if(e==='happy'||(e==='wink'&&side>0)){c.strokeStyle='#2a1c1c';c.lineWidth=15;c.lineCap='round';c.beginPath();c.arc(0,16,rx*.82,Math.PI*1.12,Math.PI*1.88);c.stroke();c.restore();return}
 if(e==='closed'){c.strokeStyle='#2a1c1c';c.lineWidth=13;c.lineCap='round';c.beginPath();c.arc(0,-14,rx*.8,Math.PI*.15,Math.PI*.85);c.stroke();c.restore();return}
 const k=e==='wide'?1.2:1;rx*=e==='wide'?1.1:1;ry*=k;const lid=e==='half'?.42:(f.lid||0);
 c.beginPath();c.ellipse(0,0,rx,ry,0,0,7);c.fillStyle='#fff';c.fill();c.save();c.clip();
 const px=(f.px||0)*rx*.42,py=(f.py||0)*ry*.42,pr=rx*(e==='wide'?.44:.66);
 c.fillStyle=f.iris||'#4a2f22';c.beginPath();c.ellipse(px,py,pr,pr*1.18,0,0,7);c.fill();c.fillStyle='#140c0c';c.beginPath();c.ellipse(px,py,pr*.66,pr*.8,0,0,7);c.fill();
 c.fillStyle='#fff';c.beginPath();c.arc(px-pr*.35,py-pr*.45,pr*.3,0,7);c.fill();c.beginPath();c.arc(px+pr*.35,py+pr*.4,pr*.15,0,7);c.fill();
 c.fillStyle='rgba(60,30,40,.16)';c.fillRect(-rx,-ry,rx*2,ry*.35);
 if(lid){c.fillStyle=f.skin;c.fillRect(-rx-4,-ry-4,rx*2+8,ry*2*lid+4);c.fillStyle='#2a1c1c';c.fillRect(-rx-4,-ry+ry*2*lid-4,rx*2+8,9)}
 c.restore();c.lineWidth=7;c.strokeStyle='#2a1c1c';c.beginPath();c.ellipse(0,0,rx,ry,0,0,7);c.stroke();
 if(f.lash){c.lineWidth=9;c.lineCap='round';for(const a of[-.5,-.9]){c.beginPath();const s=side;c.moveTo(s*rx*Math.cos(a),ry*Math.sin(a));c.lineTo(s*rx*1.4*Math.cos(a),ry*1.35*Math.sin(a));c.stroke()}}
 c.restore()}
export function drawFace(c,f){const S=512;c.clearRect(0,0,S,S);const ex=f.ex||112,ey=f.ey||212;
 if(f.blush!==0){c.fillStyle=`rgba(255,90,90,${f.blush??.28})`;for(const s of[-1,1]){c.beginPath();c.ellipse(256+s*178,312,44,28,0,0,7);c.fill()}}
 if(f.freck){c.fillStyle='rgba(160,80,40,.55)';for(const s of[-1,1])for(const[a,b]of[[128,300],[154,286],[150,316]]){c.beginPath();c.arc(256+s*a,b,6,0,7);c.fill()}}
 eye(c,256-ex,ey,56,66,f,-1);eye(c,256+ex,ey,56,66,f,1);
 // brows: + is worried, - is angry
 c.strokeStyle=f.hairc||'#3b2418';c.lineWidth=f.bw||20;c.lineCap='round';for(const s of[-1,1]){const by=ey-92-(f.by||0)*20-(f.eye==='wide'?14:0),t=(f.brow||0)*20;c.beginPath();c.moveTo(256+s*(ex+46),by+t+4);c.quadraticCurveTo(256+s*ex,by-14,256+s*(ex-44),by-t+4);c.stroke()}
 c.fillStyle='rgba(120,50,30,.30)';c.beginPath();c.ellipse(256,292,17,12,0,0,7);c.fill();
 const m=f.mouth||'smile',o=f.open||0,my=f.my||366;c.strokeStyle='#4a1d1d';c.lineWidth=14;c.lineCap='round';c.lineJoin='round';
 const cave=(w,h,top)=>{const tr=()=>{c.beginPath();if(top){c.moveTo(256-w,my-h*.4);c.quadraticCurveTo(256,my-h*.62,256+w,my-h*.4);c.bezierCurveTo(256+w*.9,my+h*.9,256-w*.9,my+h*.9,256-w,my-h*.4)}else c.ellipse(256,my,w,h,0,0,7)};tr();c.fillStyle='#6b1a22';c.fill();c.save();c.clip();c.fillStyle='#ff7d86';c.beginPath();c.ellipse(256,my+h*.75,w*.7,h*.5,0,0,7);c.fill();if(top){c.fillStyle='#fff';c.fillRect(256-w,my-h*.62,w*2,h*.34)}c.restore();tr();c.lineWidth=10;c.stroke()};
 if(m==='smile'){c.beginPath();c.moveTo(186,my-10);c.quadraticCurveTo(256,my+44,326,my-10);c.stroke()}
 else if(m==='smirk'){c.beginPath();c.moveTo(200,my+12);c.quadraticCurveTo(270,my+26,330,my-24);c.stroke()}
 else if(m==='flat'){c.beginPath();c.moveTo(202,my+4);c.lineTo(310,my+4);c.stroke()}
 else if(m==='frown'){c.beginPath();c.moveTo(192,my+26);c.quadraticCurveTo(256,my-28,320,my+26);c.stroke()}
 else if(m==='wob'){c.beginPath();c.moveTo(186,my+8);for(let i=1;i<=6;i++)c.lineTo(186+i*23,my+8+(i%2?-15:15));c.stroke()}
 else if(m==='grin'){cave(100,78,1)}else if(m==='o'){cave(38+o*14,46+o*22,0)}
 else if(m==='talk'){if(o<.12){c.beginPath();c.moveTo(200,my);c.quadraticCurveTo(256,my+22,312,my);c.stroke()}else cave(58+o*16,16+o*62,1)}
 else if(m==='teeth'){c.fillStyle='#fff';c.beginPath();c.roundRect(176,my-26,160,54,18);c.fill();c.lineWidth=10;c.stroke();c.lineWidth=5;c.beginPath();c.moveTo(176,my);c.lineTo(336,my);for(let i=1;i<5;i++){c.moveTo(176+i*32,my-26);c.lineTo(176+i*32,my+28)}c.stroke()}
 if(f.stache){c.fillStyle=f.stachec||f.hairc||'#3b2418';for(const s of[-1,1]){c.beginPath();c.moveTo(256,my-52);c.bezierCurveTo(256+s*60,my-84,256+s*120,my-40,256+s*142,my-62);c.bezierCurveTo(256+s*128,my+6,256+s*40,my+4,256,my-26);c.fill()}}
 if(f.glasses){c.strokeStyle=f.glasses;c.lineWidth=16;for(const s of[-1,1]){c.beginPath();c.roundRect(256+s*ex-78,ey-76,156,152,46);c.stroke()}c.beginPath();c.moveTo(256-ex+78,ey-6);c.lineTo(256+ex-78,ey-6);c.stroke()}
 if(f.tear){c.fillStyle='#7fd0ff';c.beginPath();c.ellipse(256-ex-26,ey+88+f.tear*50,14,22,0,0,7);c.fill();c.beginPath();c.ellipse(256+ex+26,ey+88+f.tear*50,14,22,0,0,7);c.fill()}
 if(f.sweat){c.fillStyle='#8fd6ff';c.beginPath();c.moveTo(440,60);c.quadraticCurveTo(486,130,446,142);c.quadraticCurveTo(410,130,440,60);c.fill()}}
// ---- a person
export class Guy{constructor(o={}){this.o=o={skin:'#ffc79c',hair:'short',hairc:'#5a3320',top:'#ff8a2b',pants:'#2a6fa8',shoe:'#fff',scale:1,...o};const g=this.g=new T.Group();this.g.scale.setScalar(o.scale);const sk=mat(o.skin,{roughness:.55}),tp=mat(o.top,{roughness:.7}),pn=mat(o.pants,{roughness:.75}),hr=mat(o.hairc,{roughness:.65});
  const bw=o.wide||.86;this.body=new T.Group();this.body.position.y=.52;g.add(this.body);
  this.body.add(mesh(rbox(bw,.8,.5,.13,3),tp,0,.4,0));if(o.belly)this.body.add(mesh(rbox(bw*.86,.5,.3,.14,3),mat(o.belly),0,.3,.18));
  if(o.stripe)this.body.add(mesh(rbox(bw+.02,.16,.52,.06),mat(o.stripe),0,.42,0));if(o.apron){this.body.add(mesh(rbox(bw*.78,.66,.06,.03),mat(o.apron),0,.3,.26));}
  if(o.badge)this.body.add(mesh(rbox(.16,.16,.05,.03),mat('#ffd23b',{metalness:.3,roughness:.3}),.24,.58,.26));
  if(o.hood)this.body.add(mesh(rbox(.72,.26,.3,.12,3),tp,0,.8,-.2));if(o.tie)this.body.add(mesh(rbox(.13,.44,.05,.03),mat(o.tie),0,.5,.27));if(o.collar)this.body.add(mesh(rbox(.5,.12,.52,.05),mat(o.collar),0,.78,.01));
  if(o.pocket)this.body.add(mesh(rbox(.5,.24,.05,.05),mat(o.pocket),0,.22,.255));
  this.head=new T.Group();this.head.position.set(0,.82,0);this.body.add(this.head);const hw=1.12,hh=1.0,hd=.98;this.head.add(mesh(rbox(hw,hh,hd,.2,4),sk,0,hh/2,0));
  for(const s of[-1,1])this.head.add(mesh(rbox(.1,.24,.22,.05,2),sk,s*hw/2,.46,0));
  this.cv=document.createElement('canvas');this.cv.width=this.cv.height=512;this.cx=this.cv.getContext('2d');this.tx=new T.CanvasTexture(this.cv);this.tx.colorSpace=T.SRGBColorSpace;this.tx.anisotropy=4;
  const fp=new T.Mesh(new T.PlaneGeometry(1.0,1.0),new T.MeshStandardMaterial({map:this.tx,transparent:true,roughness:.55,polygonOffset:true,polygonOffsetFactor:-2}));fp.position.set(0,.47,hd/2+.004);fp.receiveShadow=true;this.head.add(fp);
  const h=(w,a,d,x,y,z,r=.1,rx=0,rz=0)=>{const m=mesh(rbox(w,a,d,r,3),hr,x,y,z);m.rotation.set(rx,0,rz);this.head.add(m);return m};
  const H=(o.cap||o.beanie||o.helmet)?'hat':o.hair;if(H==='hat')h(1.17,.44,.24,0,.7,-.42,.1);if(H==='messy'){h(1.24,.34,1.12,0,1.02,-.03,.13);h(1.2,.62,.3,0,.72,-.45,.12);for(const[x,z,r,w]of[[-.38,.46,.25,.34],[-.08,.52,-.12,.36],[.24,.5,.2,.32],[.48,.42,-.3,.26]])h(w,.3,.22,x,.93,z,.08,0,r);h(.26,.3,.26,.05,1.24,-.1,.09,.2,.5);h(.22,.26,.22,-.24,1.2,.02,.08,0,-.4);h(.12,.34,.5,-.6,.76,-.1,.05);h(.12,.34,.5,.6,.76,-.1,.05)}
  if(H==='short'){h(1.2,.28,1.08,0,1.02,-.02,.12);h(1.18,.5,.24,0,.78,-.44,.1);h(.86,.2,.2,-.12,.98,.48,.08,0,.08)}
  if(H==='bob'){h(1.3,.3,1.16,0,1.03,-.02,.14);h(1.3,1.0,.32,0,.56,-.46,.14);h(.22,.86,.8,-.62,.6,-.12,.1);h(.22,.86,.8,.62,.6,-.12,.1);h(.7,.24,.2,-.26,.95,.5,.09,0,.15);h(.5,.22,.2,.34,.96,.5,.09,0,-.2)}
  if(H==='long'){h(1.28,.3,1.14,0,1.03,-.02,.14);h(1.26,1.5,.3,0,.32,-.48,.14);h(.2,1.1,.6,-.62,.5,-.2,.1);h(.2,1.1,.6,.62,.5,-.2,.1);h(1.0,.2,.18,0,.97,.49,.08)}
  if(H==='bun'){h(1.22,.26,1.1,0,1.02,-.03,.12);h(1.2,.6,.26,0,.72,-.45,.12);const b=mesh(new T.SphereGeometry(.3,18,14),hr,0,1.34,-.2);this.head.add(b);h(.46,.18,.18,-.3,.98,.49,.07,0,.2);h(.46,.18,.18,.3,.98,.49,.07,0,-.2)}
  if(H==='curly'){for(let i=0;i<26;i++){const a=i*2.4,r=.1+.5*Math.sqrt(i/26);const q=mesh(new T.SphereGeometry(.2,10,8),hr,Math.cos(a)*r*1.1,1.12-.35*(r*r)*1.2,Math.sin(a)*r-.05);this.head.add(q)}h(1.2,.5,.24,0,.74,-.46,.12)}
  if(H==='bald'){h(.1,.3,.6,-.57,.6,-.14,.05);h(.1,.3,.6,.57,.6,-.14,.05);h(1.16,.3,.16,0,.6,-.47,.06)}
  if(H==='pony'){h(1.22,.28,1.1,0,1.02,-.02,.12);h(1.2,.5,.24,0,.76,-.45,.1);h(.34,.9,.34,0,.66,-.76,.14,.35);h(.9,.2,.18,0,.97,.49,.08)}
  if(o.beanie){const m=mat(o.beanie,{roughness:.9});this.head.add(mesh(rbox(1.26,.46,1.14,.2,3),m,0,1.08,0));this.head.add(mesh(rbox(1.32,.2,1.2,.08,2),mat(o.beanie2||'#fff',{roughness:.9}),0,.9,0));this.head.add(mesh(new T.SphereGeometry(.2,14,10),mat(o.beanie2||'#fff',{roughness:.9}),0,1.42,0))}
  if(o.cap){const m=mat(o.cap);this.head.add(mesh(rbox(1.22,.34,1.1,.15,3),m,0,1.08,0));this.head.add(mesh(rbox(1.0,.1,.5,.05,2),m,0,.95,.68))}
  if(o.pig){for(const s of[-1,1]){h(.2,.2,.2,s*.62,1.1,-.1,.08);const q=h(.34,.62,.34,s*.82,1.3,-.1,.15,0,-s*.75);const b=mesh(rbox(.2,.2,.28,.07),mat(o.pig),s*.62,1.08,-.1);this.head.add(b)}}
  if(o.helmet){const m=mat(o.helmet,{roughness:.35});this.head.add(mesh(rbox(1.26,.42,1.14,.2,3),m,0,1.1,0),mesh(rbox(1.42,.09,1.36,.04,2),m,0,.93,.06),mesh(rbox(.16,.1,1.1,.04,2),m,0,1.33,0),mesh(rbox(.3,.26,.16,.07,2),mat('#3a3d49'),0,1.12,.6),mesh(new T.CylinderGeometry(.1,.1,.05,16).rotateX(Math.PI/2),glow('#fff7cf',1.7),0,1.12,.69,false))}
  if(o.bow){const m=mat(o.bow);for(const s of[-1,1]){const q=mesh(rbox(.28,.24,.14,.06),m,.4+s*.15,1.18,.36);q.rotation.z=s*.35;this.head.add(q)}}
  const limb=(w,l,d,m,x,y,end,eh)=>{const p=new T.Group();p.position.set(x,y,0);p.add(mesh(rbox(w,l,d,w*.36,3),m,0,-l/2+.06,0));p.add(mesh(rbox(w*1.02,eh,d*1.05,w*.3,3),end,0,-l+.02,0));return p};
  const ax=bw/2+.13;this.aL=limb(.25,.64,.28,tp,-ax,.72,sk,.2);this.aR=limb(.25,.64,.28,tp,ax,.72,sk,.2);this.body.add(this.aL,this.aR);
  this.lL=new T.Group();this.lR=new T.Group();for(const[q,s]of[[this.lL,-1],[this.lR,1]]){q.position.set(s*.22,.56,0);q.add(mesh(rbox(.36,.5,.4,.09,2),pn,0,-.22,0));
    const f=new T.Group();f.position.set(0,-.47,.07);q.add(f);q.foot=f;
    if(o.bunny){const fu=mat('#ffb3cf',{roughness:.95}),wh=mat('#fff',{roughness:.95});f.add(mesh(rbox(.46,.26,.68,.12,3),fu,0,.02,.1));for(const e of[-1,1]){const r=mesh(rbox(.11,.36,.09,.045,2),fu,e*.1,.26,.16);r.rotation.set(-.35,0,-e*.22);f.add(r);const r2=mesh(rbox(.05,.24,.03,.012,1),wh,e*.1,.27,.205);r2.rotation.set(-.35,0,-e*.22);f.add(r2);f.add(mesh(new T.SphereGeometry(.034,8,6),mat('#2a1c1c'),e*.09,.08,.435))}f.add(mesh(new T.SphereGeometry(.045,8,6),mat('#ff5f8f'),0,.02,.45))}
    else if(o.socks){f.add(mesh(rbox(.38,.2,.58,.09,3),mat('#fff'),0,0,.08));f.add(mesh(rbox(.385,.21,.13,.04),mat('#ff4d5e'),0,.0,.16));f.add(mesh(rbox(.385,.21,.1,.04),mat('#3aa0ff'),0,0,-.04))}
    else f.add(mesh(rbox(.39,.2,.56,.07,3),mat(o.shoe),0,0,.08));g.add(q)}
  if(o.skirt)this.body.add(mesh(rbox(bw+.1,.34,.62,.1,2),mat(o.skirt),0,-.06,0));
  this.fk='';this.face({})}
 face(f){f={...(this.o.face||{}),...f};f.hairc=this.o.browc||this.o.hairc;f.skin=this.o.skin;for(const k of['px','py','open','tear','by','brow'])if(f[k])f[k]=Math.round(f[k]*12)/12;const k=JSON.stringify(f);if(k!==this.fk){this.fk=k;drawFace(this.cx,f);this.tx.needsUpdate=true}return this}
 at(x,y,z,ry=0){this.g.position.set(x,y,z);this.g.rotation.set(0,ry,0);return this}
 rest(t=0,p=0){this.aL.rotation.set(0,0,-.12);this.aR.rotation.set(0,0,.12);this.lL.rotation.set(0,0,0);this.lR.rotation.set(0,0,0);this.head.rotation.set(0,0,0);this.body.rotation.set(0,0,0);const b=Math.sin(t*5+p)*.012;this.body.position.y=.52+b;this.g.scale.setScalar(this.o.scale);this.g.scale.y*=1+Math.sin(t*5+p)*.008;return this}
 arms(lx,lz,rx,rz){this.aL.rotation.set(lx,0,lz);this.aR.rotation.set(rx,0,rz);return this}
 walk(t,k=1,f=9){const s=Math.sin(t*f)*.75*k;this.lL.rotation.x=s;this.lR.rotation.x=-s;this.aL.rotation.x=-s*.9;this.aR.rotation.x=s*.9;this.body.position.y=.52+Math.abs(Math.cos(t*f))*.07*k;this.body.rotation.z=Math.sin(t*f)*.05*k;return this}
 sit(){this.lL.rotation.x=this.lR.rotation.x=-1.5;return this}}
// ---- crowd of instanced people
export function crowd(n,place,o={}){const g=new T.Group(),im=(geo,m)=>{const q=new T.InstancedMesh(geo,m,n);q.castShadow=o.cast??true;q.receiveShadow=true;q.frustumCulled=false;g.add(q);return q};const wm=r=>new T.MeshStandardMaterial({color:'#fff',roughness:r});
 const hd=im(rbox(1.08,.98,.94,.18,2),wm(.55)),hr=im(rbox(1.2,.42,1.08,.14,2),wm(.7)),bd=im(rbox(.84,.8,.5,.12,2),wm(.7)),lg=im(rbox(.74,.56,.42,.08,1),wm(.8)),aL=im(rbox(.24,.66,.26,.09,1),wm(.7)),aR=im(rbox(.24,.66,.26,.09,1),wm(.7));
 const fc=(o.faces||[{eye:'happy',mouth:'grin'},{mouth:'smile'},{mouth:'grin'},{eye:'happy',mouth:'smile'},{mouth:'grin',glasses:'#333'},{mouth:'smile',stache:1}]).map(f=>{const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.scale(.5,.5);drawFace(x,{skin:'#ffc79c',...f});const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;const q=new T.InstancedMesh(new T.PlaneGeometry(1,1),new T.MeshStandardMaterial({map:t,transparent:true,roughness:.6,polygonOffset:true,polygonOffsetFactor:-2}),Math.ceil(n/6)+1);q.frustumCulled=false;g.add(q);return q});
 const SK=['#ffc79c','#f1b184','#c98256','#8d5a3b','#ffd9b8','#a86c47'],HC=['#2b1b14','#5a3320','#d9a441','#b5532a','#8b8b93','#1c1c24','#e9e4da'],TC=['#ff5d5d','#ffb02e','#2ec4b6','#3a86ff','#8f5bd6','#ff7ab8','#5cb85c','#f2f2f2','#ff8a2b','#1f9e8f'],PC=['#2a4b7c','#4a4a58','#7a5a3c','#23395b','#5d4a7a'];const pk=(a,i)=>new T.Color(a[Math.floor(rnd(i)*a.length)]);
 const P=[];for(let i=0;i<n;i++){P.push(place(i));hd.setColorAt(i,pk(SK,i+.1));hr.setColorAt(i,pk(HC,i+7.3));const c=pk(TC,i+3.7);bd.setColorAt(i,c);aL.setColorAt(i,c);aR.setColorAt(i,c);lg.setColorAt(i,pk(PC,i+9.1))}
 const m=new T.Matrix4(),R=new T.Matrix4(),q=new T.Matrix4(),e=new T.Euler();
 g.upd=(t,k=1,up=1,show=1)=>{const cnt=fc.map(()=>0);for(let i=0;i<n;i++){const p=P[i],s=(p.s||1),ph=rnd(i+.5)*6.28,j=Math.abs(Math.sin(t*7+ph))*.35*k,sc=s*cl(typeof show==='function'?show(i):show,0,1.2);R.makeRotationY(p.ry||0);R.scale(new T.Vector3(sc,sc,sc));R.setPosition(p.x,p.y+j*s,p.z);const pu=(M,x,y,z,rz=0,oy=0)=>{q.makeRotationFromEuler(e.set(0,0,rz));q.setPosition(x,y,z);if(oy){const k2=new T.Matrix4().makeTranslation(0,oy,0);q.multiply(k2)}m.multiplyMatrices(R,q);M.setMatrixAt(i,m);return m};
   pu(lg,0,.28,0);pu(bd,0,.92,0);const w=Math.sin(t*9+ph)*.35;pu(hd,0,1.8,0,w*.12*k);pu(hr,0,2.2,-.04,w*.12*k);pu(aL,-.55,1.24,0,-(.12+up*(2.5+w)),-.27);pu(aR,.55,1.24,0,.12+up*(2.5-w),-.27);
   const f=i%fc.length;q.makeRotationZ(w*.12*k);q.setPosition(0,1.78,.476);m.multiplyMatrices(R,q);fc[f].setMatrixAt(cnt[f]++,m)}
  lg.visible=!o.nolegs;fc.forEach((f,i)=>{f.count=cnt[i];f.instanceMatrix.needsUpdate=true});for(const M of[hd,hr,bd,lg,aL,aR])M.instanceMatrix.needsUpdate=true};return g}
export function flakes(n,ext,size=.06,c='#fff'){const q=new T.InstancedMesh(new T.IcosahedronGeometry(size,0),new T.MeshBasicMaterial({color:c}),n);q.frustumCulled=false;const m=new T.Matrix4();q.upd=(t,cx=0,cy=0,cz=0,sp=2,wind=.6)=>{for(let i=0;i<n;i++){const y=ext[1]-((rnd(i)*ext[1]+t*sp*(.7+.6*rnd(i+.3)))%ext[1]),x=((rnd(i+.7)*ext[0]+t*wind+Math.sin(t*1.5+i)*.3)%ext[0])-ext[0]/2,z=rnd(i+.9)*ext[2]-ext[2]/2;m.makeTranslation(cx+x,cy+y,cz+z);q.setMatrixAt(i,m)}q.instanceMatrix.needsUpdate=true};return q}
export function confetti(n){const q=new T.InstancedMesh(new T.PlaneGeometry(.13,.2),new T.MeshStandardMaterial({color:'#fff',side:T.DoubleSide,roughness:.6}),n);q.frustumCulled=false;const C=['#ff4d6d','#ffd23b','#36d1c4','#4aa3ff','#b07bff','#7be36b'];for(let i=0;i<n;i++)q.setColorAt(i,new T.Color(C[i%6]));const m=new T.Matrix4(),e=new T.Euler();q.upd=(t,o=[0,0,0],sp=1)=>{for(let i=0;i<n;i++){const a=rnd(i)*6.28,v=(1.2+rnd(i+.2)*5)*sp,up=4.5+rnd(i+.4)*6,k=Math.max(0,t-rnd(i+.6)*.25);const d=1-Math.exp(-k*1.6);let y=o[1]+up*d*.8-Math.max(0,k-.35)*1.5;m.makeRotationFromEuler(e.set(k*(3+rnd(i+.1)*6),k*4+i,i));m.setPosition(o[0]+Math.cos(a)*v*d+Math.sin(k*3+i)*.15,k>0?Math.max(.03,y):-50,o[2]+Math.sin(a)*v*d);q.setMatrixAt(i,m)}q.instanceMatrix.needsUpdate=true};return q}
export const env=r=>{const p=new T.PMREMGenerator(r);const t=p.fromScene(new RoomEnvironment(),.04).texture;return t};
