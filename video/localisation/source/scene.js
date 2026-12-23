import * as THREE from 'three';
const q=new URLSearchParams(location.search),W=+q.get('w'),H=+q.get('h'),V=H>W,U=Math.min(W,H)/1080;
const BL='#062EBA',OR='#FD8401',INK='#0A0F24';
const M=await (await fetch('map.json')).json(),PX=M.px,K=M.K,OX=1300,OZ=1000;
await Promise.all(['B','E','S'].map(f=>document.fonts.load('40px '+f)));
const LOGO=new Image();LOGO.src='logo.jpg';await LOGO.decode();
const w=(x,y)=>new THREE.Vector3((x-OX)/PX,0,(y-OZ)/PX),wt=(x,y)=>w(x*K,y*K);
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),pr=(t,a,b)=>cl((t-a)/(b-a)),eo=x=>1-(1-cl(x))**3,eio=x=>{x=cl(x);return x*x*x*(x*(6*x-15)+10)},
 bk=x=>{x=cl(x);return 1+2.7*(x-1)**3+1.7*(x-1)**2},lp=(a,b,k)=>a+(b-a)*k;
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;
R.toneMapping=THREE.NoToneMapping;
const S=new THREE.Scene();S.fog=new THREE.Fog('#0b2a96',500,1300);
{const c=document.createElement('canvas');c.width=4;c.height=512;const g=c.getContext('2d'),l=g.createLinearGradient(0,0,0,512);l.addColorStop(0,'#04135c');l.addColorStop(.5,'#0b36c8');l.addColorStop(1,'#04135c');g.fillStyle=l;g.fillRect(0,0,4,512);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;S.background=t}
S.add(new THREE.HemisphereLight('#eaf1ff','#d9a878',1.75));const sun=new THREE.DirectionalLight('#fff0d8',2.6);sun.position.set(-260,420,170);sun.castShadow=true;
Object.assign(sun.shadow.camera,{left:-520,right:520,top:420,bottom:-420,near:10,far:1100});sun.shadow.mapSize.set(8192,8192);sun.shadow.bias=-.0006;sun.shadow.normalBias=.35;S.add(sun);R.shadowMap.autoUpdate=false;R.shadowMap.needsUpdate=true;
// sol
{const tx=await new THREE.TextureLoader().loadAsync('ground.jpg');tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=8;
const sh=new THREE.Shape(M.slab.map(([x,y])=>new THREE.Vector2(x,-y))),g=new THREE.ExtrudeGeometry(sh,{depth:30,bevelEnabled:false}),uv=g.attributes.uv,p=g.attributes.position,TW=M.size[0]+2*M.P,TH=M.size[1]+2*M.P;
for(let i=0;i<p.count;i++)uv.setXY(i,(p.getX(i)+M.P)/TW,1-(-p.getY(i)+M.P)/TH);
const m=new THREE.Mesh(g,[new THREE.MeshLambertMaterial({map:tx}),new THREE.MeshLambertMaterial({color:'#8a4a26'})]);m.scale.setScalar(1/PX);m.rotation.x=-Math.PI/2;m.position.set(-OX/PX,-30/PX,-OZ/PX);m.receiveShadow=true;S.add(m)}
// bâtiments
const box=new THREE.BoxGeometry(1,1,1),D3=new THREE.Object3D(),n=M.b.length-1;
let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const wall=new THREE.InstancedMesh(box,new THREE.MeshLambertMaterial(),n),roof=new THREE.InstancedMesh(box,new THREE.MeshLambertMaterial(),n);
const C=(r,g,b)=>new THREE.Color().setRGB(r/255,g/255,b/255,THREE.SRGBColorSpace);
const WC=['#efe2cf','#e6d3b8','#f3ece0','#dcc3a3','#e9d8c8'];
M.b.slice(1).forEach(([x,y,a,b,an,r,g,bl],i)=>{const p=w(x,y),ar=a*b/PX/PX,h=(ar>300?5.6:ar>80?3.9:3)+rnd()*.9;D3.rotation.set(0,-an*Math.PI/180,0);
 D3.position.set(p.x,h/2,p.z);D3.scale.set(a/PX*.94,h,b/PX*.94);D3.updateMatrix();wall.setMatrixAt(i,D3.matrix);wall.setColorAt(i,new THREE.Color(WC[i%5]));
 D3.position.y=h+.15;D3.scale.set(a/PX,.35,b/PX);D3.updateMatrix();roof.setMatrixAt(i,D3.matrix);const c=C(r,g,bl),o={};c.getHSL(o);c.setHSL(o.h,cl(o.s*1.15),cl(o.l,.12,.72));roof.setColorAt(i,c)});
for(const m of[wall,roof]){m.castShadow=m.receiveShadow=true;m.frustumCulled=false;S.add(m)}
// arbres
{const g=new THREE.IcosahedronGeometry(1,2),pos=g.attributes.position;for(let i=0;i<pos.count;i++){const v=new THREE.Vector3().fromBufferAttribute(pos,i),k=1+.13*Math.sin(v.x*7+v.y*5)*Math.cos(v.z*6);pos.setXYZ(i,v.x*k,v.y*k,v.z*k)}g.computeVertexNormals();
const N=M.trees.length,cr=new THREE.InstancedMesh(g,new THREE.MeshLambertMaterial(),N*2),tr=new THREE.InstancedMesh(new THREE.CylinderGeometry(.22,.32,1,6),new THREE.MeshLambertMaterial({color:'#6b4a2e'}),N);
M.trees.forEach(([x,y,r],i)=>{const p=w(x,y);r=r/PX*1.15;const h=2+r*.9;D3.rotation.set(0,rnd()*6,0);D3.position.set(p.x,h/2,p.z);D3.scale.set(1,h,1);D3.updateMatrix();tr.setMatrixAt(i,D3.matrix);
 for(let k=0;k<2;k++){D3.position.set(p.x+(k?r*.35:0),h+r*(k?.75:.25),p.z+(k?-r*.25:0));D3.scale.set(r*(k?.7:1),r*(k?.6:.78),r*(k?.7:1));D3.updateMatrix();cr.setMatrixAt(i*2+k,D3.matrix);cr.setColorAt(i*2+k,new THREE.Color().setHSL(.29+rnd()*.05,.42,.25+rnd()*.09))}});
for(const m of[cr,tr]){m.castShadow=m.receiveShadow=true;m.frustumCulled=false;S.add(m)}}
// palmier voisin
{const p=w(121,1399),g=new THREE.Group(),t=new THREE.Mesh(new THREE.CylinderGeometry(.2,.35,7,8),new THREE.MeshLambertMaterial({color:'#7a5a3a'}));t.position.y=3.5;g.add(t);
for(let i=0;i<16;i++){const s=[],a=i/16*6.283+(i%2)*.1;const f=new THREE.PlaneGeometry(.9,4.4,1,6);f.translate(0,2.2,0);const q=f.attributes.position;for(let j=0;j<q.count;j++){const y=q.getY(j),x=q.getX(j)*(1-Math.abs(y/4.4-.35));q.setXYZ(j,x,1.1*Math.sin(y/4.4*2.6)*(i%2?1.2:.6)-y*y*.05,y)}f.computeVertexNormals();const m=new THREE.Mesh(f,new THREE.MeshLambertMaterial({color:i%2?'#3f7a35':'#2f6330',side:2}));m.position.y=7;m.rotation.y=a;g.add(m)}
g.traverse(o=>o.castShadow=true);g.position.copy(p);S.add(g)}
// NTIC
const NB=M.b[0],NP=w(NB[0],NB[1]),nt=new THREE.Group();nt.position.copy(NP);nt.rotation.y=-NB[4]*Math.PI/180;S.add(nt);
const nh=4.2,nw=NB[2]/PX,nd=NB[3]/PX;
const mk=(g,c,x,y,z,e)=>{const m=new THREE.Mesh(g,new THREE.MeshLambertMaterial({color:c,emissive:e||'#000'}));m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;nt.add(m);return m};
mk(new THREE.BoxGeometry(nw*.94,nh,nd*.94),'#ffffff',0,nh/2,0);const nroof=mk(new THREE.BoxGeometry(nw*1.04,.4,nd*1.04),'#b7d36c',0,nh+.2,0);
mk(new THREE.BoxGeometry(.12,2.3,1.5),BL,nw*.47,1.15,1.6);mk(new THREE.BoxGeometry(.12,1.3,1.6),'#7fa8ff',nw*.47,1.9,-1.9);
function tex(cw,ch,f){const c=document.createElement('canvas');c.width=cw;c.height=ch;f(c.getContext('2d'));const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
function rr(g,x,y,a,b,r,c){g.fillStyle=c;g.beginPath();g.roundRect(x,y,a,b,r);g.fill()}
function logo(g,x,y,r){const s=Math.min(LOGO.width,LOGO.height);g.save();g.beginPath();g.arc(x,y,r,0,7);g.clip();g.drawImage(LOGO,(LOGO.width-s)/2,(LOGO.height-s)/2,s,s,x-r,y-r,2*r,2*r);g.restore()}
{const s=new THREE.Mesh(new THREE.PlaneGeometry(nd*.92,1.15),new THREE.MeshBasicMaterial({map:tex(1024,146,g=>{g.fillStyle=BL;g.fillRect(0,0,1024,146);g.fillStyle='#fff';g.font='92px B';g.textAlign='center';g.textBaseline='middle';g.fillText('NTIC SOLUTION',512,78)})}));s.position.set(nw*.47+.1,nh-.65,0);s.rotation.y=Math.PI/2;nt.add(s)}
// faisceau + anneaux
const beam=new THREE.Mesh(new THREE.CylinderGeometry(2.2,2.2,160,24,1,true),new THREE.MeshBasicMaterial({color:OR,transparent:true,opacity:.35,side:2,depthWrite:false,fog:false,alphaMap:tex(4,256,g=>{const l=g.createLinearGradient(0,0,0,256);l.addColorStop(0,'#000');l.addColorStop(1,'#fff');g.fillStyle=l;g.fillRect(0,0,4,256)})}));beam.position.copy(NP).setY(84);S.add(beam);
const rings=[0,1,2].map(()=>{const m=new THREE.Mesh(new THREE.RingGeometry(.93,1,72),new THREE.MeshBasicMaterial({color:OR,transparent:true,side:2,depthWrite:false}));m.rotation.x=-Math.PI/2;m.position.copy(NP).setY(.5);S.add(m);return m});
// itinéraire
const RT=[[1540,1190],[1475,1040],[1447,900],[1432,790],[1340,745],[1250,712],[1130,665],[1010,612],[880,570],[765,512],[620,462],[480,405],[345,352],[300,470],[255,600],[200,730],[150,865],[127,920]].map(p=>wt(...p));
let pts=[];for(let i=0;i<RT.length-1;i++){const L=RT[i].distanceTo(RT[i+1]),m=Math.ceil(L/1);for(let j=0;j<m;j++)pts.push(RT[i].clone().lerp(RT[i+1],j/m))}pts.push(RT.at(-1));
const smooth=(P,r)=>P.map((_,i)=>{const s=new THREE.Vector3();const k=Math.min(r,i,P.length-1-i);for(let j=-k;j<=k;j++)s.add(P[i+j]);return s.divideScalar(2*k+1)});
pts=smooth(pts,5);const cum=[0];for(let i=1;i<pts.length;i++)cum.push(cum[i-1]+pts[i].distanceTo(pts[i-1]));const LEN=cum.at(-1);
const at=(P,s)=>{const f=cl(s/LEN)*(P.length-1),i=Math.min(P.length-2,Math.floor(f));return P[i].clone().lerp(P[i+1],f-i)};
const near=(v)=>{let b=0,d=1e9;pts.forEach((p,i)=>{const e=p.distanceTo(v);if(e<d){d=e;b=i}});return cum[b]};
const sT1=near(wt(1432,790)),sT2=near(wt(345,352)),sHot=near(wt(1470,1000));window.INFO={LEN,sT1,sT2,sHot};
function ribbon(wd,col,y,op){const v=[],ix=[];pts.forEach((p,i)=>{const a=pts[Math.max(0,i-1)],b=pts[Math.min(pts.length-1,i+1)],d=b.clone().sub(a).normalize(),nx=-d.z*wd/2,nz=d.x*wd/2;v.push(p.x+nx,y,p.z+nz,p.x-nx,y,p.z-nz);if(i)ix.push(2*i-2,2*i-1,2*i,2*i-1,2*i+1,2*i)});const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setIndex(ix);const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:col,side:2,transparent:true,opacity:op,depthWrite:false}));m.frustumCulled=false;S.add(m);return m}
const rbW=ribbon(5,'#ffffff',.25,.95),rbO=ribbon(3.4,OR,.4,1);rbW.renderOrder=1;rbO.renderOrder=2;
const ar=new THREE.Group();{const s=new THREE.Shape();s.moveTo(0,5);s.lineTo(3.6,-3.6);s.lineTo(0,-1.8);s.lineTo(-3.6,-3.6);const g=new THREE.ExtrudeGeometry(s,{depth:1.2,bevelEnabled:true,bevelSize:.5,bevelThickness:.4});const m=new THREE.Mesh(g,new THREE.MeshLambertMaterial({color:BL,emissive:'#1238c8'}));m.rotation.x=-Math.PI/2;const o=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:'#fff'}));o.rotation.x=-Math.PI/2;o.scale.set(1.3,1.3,.5);ar.add(m,o)}S.add(ar);
// texte géant dans la scène (derrière les bâtiments)
function giant(txt,hh){const t=tex(2048,420,g=>{g.font='400px B';const k=Math.min(1,2000/g.measureText(txt).width);g.font=400*k+'px B';g.fillStyle='#fff';g.textAlign='center';g.textBaseline='middle';g.fillText(txt,1024,225)});const m=new THREE.Mesh(new THREE.PlaneGeometry(hh*2048/420,hh),new THREE.MeshBasicMaterial({map:t,transparent:true,fog:false,depthWrite:false}));S.add(m);return m}
const G1=giant('TROUVER ?',30),G2=giant('NTIC',15);
const ovW=ribbon(17,'#ffffff',9,1),ovO=ribbon(11,OR,9.5,1);ovW.renderOrder=3;ovO.renderOrder=4;ovW.material.depthTest=ovO.material.depthTest=false;ovW.material.fog=ovO.material.fog=false;
const cam=new THREE.PerspectiveCamera(V?46:36,W/H,1,3000);
// ---- temps
const T={sw:3.6,go:5.6,h:8.2,t1:10.6,t2:20.8,ar:26,orb:26,top:31.6,end:35.6,E:41.2};window.T_END=T.E;window.TM=T;
const keys=[[T.go,0],[T.h,sHot],[T.t1,sT1],[T.t2,sT2],[T.ar,LEN]];
// interpolation monotone (vitesse continue)
const sOf=t=>{if(t<=keys[0][0])return 0;if(t>=T.ar)return LEN;let i=0;while(t>keys[i+1][0])i++;const sl=j=>(keys[j+1][1]-keys[j][1])/(keys[j+1][0]-keys[j][0]),m=j=>j==0||j==keys.length-1?0:2*sl(j-1)*sl(j)/(sl(j-1)+sl(j));const[a,ya]=keys[i],[b,yb]=keys[i+1],h=b-a,x=(t-a)/h;return ya*(1+2*x)*(1-x)**2+h*m(i)*x*(1-x)**2+yb*x*x*(3-2*x)+h*m(i+1)*x*x*(x-1)};
const camP=smooth(pts,38);
const follow=s=>{const p=at(pts,s),a=at(camP,s-24),b=at(camP,s+24);const d=b.sub(a).setY(0).normalize();return{p:p.clone().addScaledVector(d,V?-58:-62).setY(V?56:46),l:p.clone().addScaledVector(d,V?20:22).setY(0)}};
const orb=(c,a,r,h,ly=0)=>({p:new THREE.Vector3(c.x+r*Math.cos(a),h,c.z+r*Math.sin(a)),l:c.clone().setY(ly)});
const mix=(A,B,k)=>({p:A.p.clone().lerp(B.p,k),l:A.l.clone().lerp(B.l,k)});
const MID=new THREE.Vector3(-20,0,-45);
const topv=k=>V?{p:new THREE.Vector3(275,lp(1230,1290,k),-5),l:new THREE.Vector3(-55,0,-5)}:{p:new THREE.Vector3(20,lp(690,730,k),320),l:new THREE.Vector3(20,0,25)};
const FA=.12;
function camera(t){
 const A=u=>orb(NP,lp(.9,.45,u/4),lp(V?120:115,V?92:86,eo(u/4)),lp(80,52,eo(u/4)),V?8:6);
 if(t<T.sw)return A(t);
 if(t<T.go){const k=eio(pr(t,T.sw,T.go)),m=Math.sin(k*Math.PI);return mix(mix(A(t),follow(sOf(t)),k),topv(0),m)}
 const O=u=>orb(NP,lp(-.15,.75,eio(u/5.6)),lp(V?36:34,V?30:27,u/5.6),lp(19,13,u/5.6),V?5:4);
 if(t<T.ar-.9)return follow(sOf(t));
 if(t<T.ar+.9)return mix(follow(sOf(t)),O(t-T.orb),eio(pr(t,T.ar-.9,T.ar+.9)));
 if(t<T.top)return O(t-T.orb);
 return mix(O(t-T.orb),topv(pr(t,T.top,T.end)),eio(pr(t,T.top,T.top+1.5)));
}
// ---- repères
const LM=[['Hôtel Cascades Palace',1625,970,12,()=>[T.go-.3,T.h+1.2],'#fff'],['Hôtel Eben-Ezer',1375,672,9,()=>[T.h+.3,T.t1+1.6],'#fff'],['Laiterie Kossam',1138,688,7,()=>[T.t1+1,T.t1+4.2],'#fff'],
['Sect 15 Banfora',819,450,8,()=>[T.t1+4,T.t1+7.2],'#fff'],['Mosquée de Tatana',713,597,8,()=>[T.t1+4.6,T.t1+7.6],'#fff'],['Maison des Bonnes Choses',398,402,7,()=>[T.t2-2.8,T.t2+1.3],'#fff']];
const out=document.createElement('canvas');out.width=W;out.height=H;const g=out.getContext('2d',{willReadFrequently:true});document.body.append(out);
const proj=v=>{const p=v.clone().project(cam);return[(p.x+1)/2*W,(1-p.y)/2*H,p.z<1]};
let t0=0;function pill(txt,v,hh,k,main,dy=0){if(k<=0)return;const b=proj(v),a=proj(v.clone().setY(hh));if(!a[2])return;const s=U*(main?1.25:1),fs=34*s;g.font=fs+'px E';const tw=g.measureText(txt).width,pw=tw+(main?104:56)*s,ph=62*s;let x=cl(a[0],pw/2+20*U,W-pw/2-20*U),y=a[1]-40*s+dy*U;if(t0>=T.go&&t0<T.top){if(V)y=Math.max(y,560*U);else{y=Math.max(y,50*U);if(x-pw/2<960*U&&y<345*U)y=345*U}}
 g.save();g.globalAlpha=cl(k*2);g.strokeStyle='#fff';g.lineWidth=4*s;g.beginPath();g.moveTo(b[0],b[1]);g.lineTo(lp(b[0],x,k),lp(b[1],y,k));g.stroke();g.fillStyle=OR;g.beginPath();g.arc(b[0],b[1],8*s,0,7);g.fill();
 g.translate(x,y);const z=bk(k);g.scale(z,z);g.shadowColor='rgba(4,15,70,.45)';g.shadowBlur=18*s;rr(g,-pw/2,-ph/2,pw,ph,ph/2,main?OR:'#fff');g.shadowBlur=0;g.fillStyle=main?'#fff':BL;g.textAlign='center';g.textBaseline='middle';if(main)logo(g,-pw/2+34*s,0,27*s);g.fillText(txt,main?26*s:0,2*s);g.restore()}
const ICO={dot:g=>{g.beginPath();g.arc(0,0,15,0,7);g.fill();g.lineWidth=6;g.beginPath();g.arc(0,0,29,0,7);g.stroke()},
left:g=>{g.lineWidth=12;g.beginPath();g.moveTo(20,32);g.lineTo(20,-2);g.quadraticCurveTo(20,-14,8,-14);g.lineTo(-24,-14);g.stroke();g.beginPath();g.moveTo(-8,-32);g.lineTo(-27,-14);g.lineTo(-8,4);g.stroke()},
up:g=>{g.lineWidth=12;g.beginPath();g.moveTo(0,32);g.lineTo(0,-26);g.stroke();g.beginPath();g.moveTo(-20,-8);g.lineTo(0,-29);g.lineTo(20,-8);g.stroke()},
pin:g=>{g.beginPath();g.arc(0,-8,22,2.6,.54);g.lineTo(0,34);g.closePath();g.fill();g.fillStyle=OR;g.beginPath();g.arc(0,-8,8,0,7);g.fill()}};
const D1=Math.round((sT2-sT1)/10)*10,D2=Math.round((LEN-sT2)/10)*10,D0=Math.round((sT1-sHot)/10)*10;window.INFO.D=[D0,D1,D2];
const ST=[[T.go,T.t1-1.5,'dot','DÉPART SUR LA N2','Devant l’Hôtel Cascades Palace'],[T.t1-1.5,T.t1+1.3,'left','TOURNEZ À GAUCHE','Juste avant l’Hôtel Eben-Ezer'],[T.t1+1.3,T.t2-2.4,'up','TOUT DROIT · '+D1+' M','Laiterie, puis carrefour de la mosquée'],
[T.t2-2.4,T.t2+1.1,'left','ENCORE À GAUCHE','Carrefour Maison des Bonnes Choses'],[T.t2+1.1,T.ar-.5,'up','TOUT DROIT · '+D2+' M','Dans la grande voie en terre'],[T.ar-.5,T.top,'pin','VOUS Y ÊTES !','À droite : le bâtiment au toit vert clair']];
window.STEPS=ST.map(s=>s[0]);
function step(t){ST.forEach(([a,b,ic,h1,h2],i)=>{if(t<a||t>b+.25)return;const k=bk(pr(t,a,a+.4)),o=pr(t,b,b+.25);const cw=(V?920:860)*U,ch=190*U,x=V?(W-cw)/2:70*U,y=(V?265:i==5?800:70)*U;g.save();g.globalAlpha=1-o;g.translate(x-(1-k)*W*.9-o*140*U,y);
 g.shadowColor='rgba(4,15,70,.5)';g.shadowBlur=34*U;rr(g,0,0,cw,ch,34*U,'#fff');g.shadowBlur=0;const last=i==5;rr(g,18*U,18*U,154*U,154*U,26*U,last?OR:BL);g.save();g.translate(95*U,95*U);const p=1+.09*Math.sin(t*8);g.scale(1.45*U*p,1.45*U*p);g.strokeStyle=g.fillStyle='#fff';g.lineCap=g.lineJoin='round';ICO[ic](g);g.restore();
 g.textBaseline='middle';g.fillStyle=last?OR:BL;let fs=62*U;g.font=fs+'px B';const mw=cw-225*U;if(g.measureText(h1).width>mw){fs*=mw/g.measureText(h1).width;g.font=fs+'px B'}g.fillText(h1,200*U,72*U);
 g.fillStyle=INK;fs=38*U;g.font=fs+'px S';if(g.measureText(h2).width>mw){fs*=mw/g.measureText(h2).width;g.font=fs+'px S'}g.fillText(h2,200*U,133*U);g.restore()})
 if(t>T.go&&t<T.top){const n=6,c=ST.filter(s=>t>=s[0]).length,cw=(V?920:860)*U,x=V?(W-cw)/2:70*U,y=(V?475:c==6?1010:280)*U,gp=12*U,sw=(cw-gp*(n-1))/n;for(let i=0;i<n;i++)rr(g,x+i*(sw+gp),y,sw,10*U,5*U,i<c?OR:'rgba(255,255,255,.55)')}}
function word(txt,x,y,fs,col,k,f='B'){if(k<=0)return;g.save();g.font=fs+'px '+f;g.textAlign='center';g.textBaseline='middle';g.globalAlpha=cl(k*2);g.translate(x,y+(1-eo(k))*60*U);const z=lp(1.35,1,eo(k));g.scale(z,z);g.shadowColor='rgba(3,12,60,.75)';g.shadowBlur=26*U;g.fillStyle=col;g.fillText(txt,0,0);g.restore()}
const C0=V?W/2:W*.5;
window.frame=t=>{
 t0=t;const c=camera(t);let sh=0;for(const b of[T.t1,T.t2,T.ar])sh+=Math.exp(-Math.abs(t-b)*5);cam.fov=(V?46:36)*(1-.06*sh);cam.updateProjectionMatrix();cam.position.copy(c.p);cam.lookAt(c.l);
 const s=sOf(t),idx=Math.round(s/LEN*(pts.length-1)),full=t>T.top;const im=t<T.sw?pts.length-1:0;
 const cnt=full?pts.length-1:(t<T.go-1?0:idx);rbO.geometry.setDrawRange(0,cnt*6);rbW.geometry.setDrawRange(0,t<1?0:t<T.go?Math.round((pts.length-1)*eo(pr(t,1,3)))*6:Infinity);
 const wide=full?lp(1,2.2,eio(pr(t,T.top,T.top+1.5))):1;const mid=t>T.sw+.5&&t<T.go-.5,ov=full||mid;ovW.visible=ovO.visible=ov;const ok=full?eio(pr(t,T.top+.8,T.top+2.3)):1;ovW.geometry.setDrawRange(0,Math.round((pts.length-1)*ok)*6);ovO.geometry.setDrawRange(0,Math.round((pts.length-1)*ok)*6);ovW.material.opacity=ovO.material.opacity=full?pr(t,T.top+.8,T.top+1.1):Math.min(pr(t,T.sw+.5,T.sw+.8),1-pr(t,T.go-.8,T.go-.5));S.fog.near=ov?2500:500;S.fog.far=ov?4000:1300;
 ar.visible=t>T.go-1.4&&t<T.ar+.05;const p=at(pts,s),p2=at(pts,Math.min(LEN,s+3)),p1=at(pts,s-3);ar.position.copy(p).setY(1.6+.5*Math.sin(t*6));ar.rotation.y=Math.atan2(-(p2.x-p1.x),-(p2.z-p1.z));ar.scale.setScalar(1.15);
 const far=t<T.ar-2||full;beam.visible=far;beam.scale.set(full?3:1,1,full?3:1);beam.material.opacity=(.35+.15*Math.sin(t*5))*(full?pr(t,T.top+1,T.top+1.5):1);
 rings.forEach((m,i)=>{const ph=(t*.7+i/3)%1,r=(full?46:15)*ph+3;m.scale.setScalar(r);m.material.opacity=(1-ph)*.9});
 nroof.material.emissive.set(OR).multiplyScalar(t>T.ar-1&&t<T.top?.12+.12*Math.sin(t*6):0);
 // texte derrière
 const dir=c.l.clone().sub(c.p).setY(0).normalize();
 G1.visible=t<T.sw+.8;if(G1.visible){const k=bk(pr(t,-.35,.35));G1.position.copy(NP).addScaledVector(dir,V?62:62).setY(lp(-20,V?14:4,k));G1.quaternion.copy(cam.quaternion);G1.material.color.set(OR);G1.scale.setScalar(V?.52:.8);G1.material.opacity=1-pr(t,T.sw,T.sw+.7)}
 G2.visible=t>T.ar&&t<T.top+.5;if(G2.visible){const k=bk(pr(t,T.ar+.5,T.ar+1.1));G2.position.copy(NP).addScaledVector(dir,20).setY(lp(-9,V?8.6:8,k));G2.quaternion.copy(cam.quaternion);G2.scale.setScalar(V?.46:.8);G2.material.opacity=1-pr(t,T.top,T.top+.4)}
 R.render(S,cam);g.clearRect(0,0,W,H);g.drawImage(R.domElement,0,0);
 for(const[tx,x,y,h,f]of LM){const[a,b]=f();let k=pr(t,a,a+.45)*(1-pr(t,b,b+.3));pill(tx,wt(x,y),h+6,k)}
 if(t<T.sw+.6)pill('NTIC SOLUTION',NP,8,1-pr(t,T.sw,T.sw+.5),1);
 if(t>T.t2+2&&t<T.ar+.8)pill('NTIC SOLUTION',NP,13,pr(t,T.t2+2,T.t2+2.5)*(1-pr(t,T.ar-.7,T.ar-.3)),1);
 if(t<T.sw+.5){const o=1-pr(t,T.sw,T.sw+.4);const y=(V?330:130)*U;g.save();g.globalAlpha=o;const gr=g.createLinearGradient(0,0,0,H*.4);gr.addColorStop(0,'rgba(3,14,80,.25)');gr.addColorStop(1,'rgba(3,14,80,0)');g.fillStyle=gr;g.fillRect(0,0,W,H*.4);if(o>0){if(V){word('OÙ NOUS',C0,y-15*U,190*U,'#fff',o*pr(t,-.3,.15))}else word('OÙ NOUS',C0,y-35*U,124*U,'#fff',o*pr(t,-.3,.15));{const z=eo(pr(t,.8,1.2))*o;if(z>0)rr(g,C0-520*U*z,(V?1240:937)*U,1040*U*z,96*U,48*U,BL)}word('Secteur 15 · Quartier Tatana · Banfora',C0,(V?1290:985)*U,(V?48:46)*U,'#fff',o*pr(t,1.05,1.35),'E')}g.restore()}
 step(t);
 // vue d'ensemble
 if(t>T.top+.9&&t<T.end+.5){const k=a=>pr(t,T.top+a,T.top+a+.4);pill('Départ : Cascades Palace',wt(1475,1000),20,k(1.1));pill(D1+' m',wt(870,566),14,k(1.4));pill(D2+' m',wt(235,650),14,k(1.7));pill('NTIC SOLUTION',NP,34,k(2),1,V?210:0);
  const y=(V?330:800)*U,TX=V?C0:W*.47;word('2 VIRAGES À GAUCHE',TX,y,(V?88:80)*U,'#fff',k(.7));word('≈ 900 m depuis l’Hôtel Cascades Palace',TX,y+(V?92:80)*U,44*U,'#fff',k(1.1),'E');
  // nord
  const nx=W-(V?120:130)*U,ny=(V?1240:300)*U,a=proj(MID),b=proj(MID.clone().add(new THREE.Vector3(60,0,60))),an=Math.atan2(b[1]-a[1],b[0]-a[0]);g.save();g.globalAlpha=k(1.2);g.translate(nx,ny);g.fillStyle='#fff';g.beginPath();g.arc(0,0,56*U,0,7);g.fill();g.save();g.rotate(an);g.fillStyle=OR;g.beginPath();g.moveTo(44*U,0);g.lineTo(-4*U,-15*U);g.lineTo(-4*U,15*U);g.fill();g.fillStyle=BL;g.beginPath();g.moveTo(-44*U,0);g.lineTo(-4*U,-15*U);g.lineTo(-4*U,15*U);g.fill();g.restore();g.font=36*U+'px B';g.fillStyle='#fff';g.textAlign='center';g.textBaseline='middle';g.fillText('N',82*U*Math.cos(an),82*U*Math.sin(an));g.restore()}
 // carte de fin
 if(t>T.end){const k=eio(pr(t,T.end,T.end+.6));g.save();g.beginPath();const o=proj(NP);g.arc(o[0],o[1],k*Math.hypot(W,H)*1.05,0,7);g.clip();const l=g.createLinearGradient(0,0,0,H);l.addColorStop(0,'#0a3be0');l.addColorStop(1,'#041e80');g.fillStyle=l;g.fillRect(0,0,W,H);
  const q=a=>pr(t,T.end+a,T.end+a+.4);const lx=V?W/2:W*.24,ly=V?500*U:H/2,lr=Math.max(0,(V?190:250)*U*bk(q(.3)));for(let i=0;i<3;i++){const ph=(t*.5+i/3)%1;g.strokeStyle='rgba(255,255,255,'+(1-ph)*.35+')';g.lineWidth=4*U;g.beginPath();g.arc(lx,ly,lr*(1+ph*.7),0,7);g.stroke()}
  if(lr>1){g.fillStyle='#fff';g.beginPath();g.arc(lx,ly,lr*1.05,0,7);g.fill();logo(g,lx,ly,lr)}
  const cx=V?W/2:W*.67,y=V?790*U:270*U;word('NTIC SOLUTION',cx,y,(V?116:106)*U,'#fff',q(.5));word('L’UNIVERS DU DIGITAL',cx,y+88*U,54*U,OR,q(.7));
  word('Sites web · Applications · Logiciels',cx,y+168*U,42*U,'#fff',q(.9),'S');
  word('Secteur 15, Quartier Tatana, Banfora',cx,y+(V?262:250)*U,46*U,'#fff',q(1.1),'E');
  const kk=bk(q(1.4));if(kk>0){g.save();g.translate(cx,y+(V?420:400)*U);const pz=kk*(1+.025*Math.sin(t*7));g.scale(pz,pz);rr(g,-430*U,-76*U,860*U,152*U,76*U,OR);g.fillStyle='#fff';g.textAlign='center';g.textBaseline='middle';g.font=36*U+'px E';g.fillText('WhatsApp : écrivez « SITE »',0,-32*U);g.font=66*U+'px B';g.fillText('+226 69 69 69 24',0,28*U);g.restore()}g.restore()}
};
window.READY=1;
