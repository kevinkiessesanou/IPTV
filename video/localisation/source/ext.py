import cv2,numpy as np,json,sys
from skimage.segmentation import felzenszwalb
from scipy import ndimage as nd
D=sys.argv[1]; PX=3.33; K=2777/1800
m=cv2.imread(D+'/mosaic.png'); valid=(m.sum(2)>0).astype(np.uint8)
valid=cv2.morphologyEx(valid,cv2.MORPH_CLOSE,np.ones((9,9)))
# routes (coord. vignette) : tracé, largeur m
R=[([(1640,1390),(1600,1310),(1540,1190),(1475,1040),(1447,900),(1432,790),(1420,700),(1412,560)],9,'asphalt'),
 ([(1432,790),(1340,745),(1250,712),(1130,665),(1010,612),(880,570),(765,512),(620,462),(480,405),(345,352),(230,305),(100,255)],10,'dirt'),
 ([(445,90),(400,200),(345,352),(300,470),(255,600),(200,730),(150,865),(118,935),(85,1010)],10,'dirt'),
 ([(870,340),(810,440),(760,510),(730,590),(690,680),(670,760)],8,'dirt'),
 ([(945,450),(905,545)],6,'dirt'),([(880,590),(862,680)],5,'dirt'),([(1165,700),(1130,790)],6,'dirt'),
 ([(1560,850),(1620,790),(1720,685)],7,'dirt'),([(1265,1100),(1380,1130),(1480,1160),(1550,1190)],7,'dirt'),([(1800,1095),(1700,1150),(1600,1190)],7,'dirt'),
 ([(1290,745),(1310,680)],5,'dirt'),([(85,790),(165,815)],7,'dirt'),([(190,835),(205,840)],6,'dirt')]
road=np.zeros(m.shape[:2],np.uint8)
for p,w,t in R: cv2.polylines(road,[np.int32(np.array(p)*K)],False,255,int(w*PX))
lab=cv2.cvtColor(m,cv2.COLOR_BGR2LAB).astype(int); hsv=cv2.cvtColor(m,cv2.COLOR_BGR2HSV).astype(int)
f=cv2.bilateralFilter(m,9,40,7)
seg=felzenszwalb(f,scale=130,sigma=.8,min_size=90)
n=seg.max()+1; idx=np.arange(n)
mean=np.stack([nd.mean(lab[...,c],seg,idx) for c in range(3)],1)
objs=nd.find_objects(seg+1); B=[]
for i,o in enumerate(objs):
    if o is None: continue
    s=(seg[o]==i); 
    if valid[o][s].mean()<.98: continue
    a=s.sum()/PX**2
    if not 9<a<700: continue
    L_,A_,B_=mean[i][0]*100/255,mean[i][1]-128,mean[i][2]-128
    green=A_<-7 and L_<62; ground=(A_>12 and B_>18 and 45<L_<78); dark=L_<38
    s8=cv2.morphologyEx(s.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
    cs,_=cv2.findContours(s8,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    if not cs: continue
    c=max(cs,key=cv2.contourArea); r=cv2.minAreaRect(c); w,h=r[1]
    if min(w,h)<2.4*PX: continue
    rect=cv2.contourArea(c)/(w*h)
    if rect<(.72 if not ground else .85) or green or dark or max(w,h)/min(w,h)>6: continue
    if ground and L_<70 and a>60 and rect<.9: continue
    cx,cy=r[0][0]+o[1].start,r[0][1]+o[0].start
    if road[int(np.clip(cy,0,road.shape[0]-1)),int(np.clip(cx,0,road.shape[1]-1))] : continue
    bx=cv2.boxPoints(((cx,cy),(w,h),r[2])); 
    t=np.zeros_like(road); cv2.fillPoly(t,[np.int32(bx)],255)
    if (t&road).sum()/max(1,t.sum())>.12: continue
    col=np.median(m[o][s],0)
    B.append([cx,cy,w,h,r[2],col[2],col[1],col[0],a])
B.sort(key=lambda b:-b[8]); keep=[];occ=np.zeros_like(road)
def add(b,force=False):
    t=np.zeros_like(road); cv2.fillPoly(t,[np.int32(cv2.boxPoints(((b[0],b[1]),(b[2],b[3]),b[4])))],1)
    if force or (t&occ).sum()<.2*t.sum(): occ[t>0]=1; keep.append([round(float(v),2) for v in b[:8]])
N=(128.5,1439.3,22.6,28,15,176,205,110)
# repères saisis à la main (vignette: cx,cy,w,h,angle)
H=[(1625,970,30,58,-6,235,120,60),(1375,672,48,60,24,200,200,196),(1075,690,64,32,22,232,120,78),(1232,772,34,70,22,205,212,220),
 (1293,1190,50,80,22,238,180,170),(1328,1205,30,78,22,240,200,130),(1365,1222,40,78,22,238,185,95),(1300,948,44,36,22,190,75,70),(1285,1035,40,80,14,200,95,100),(1498,1262,34,64,-25,135,60,55),
 (708,595,15,40,18,120,215,150),(1230,630,38,34,22,90,150,195),(570,168,50,34,-28,60,85,125),(1712,850,24,76,-8,235,135,65),(1743,868,24,76,-8,235,135,65)]
add(N,True)
for h in H: add([h[0]*K,h[1]*K,h[2]*K,h[3]*K,*h[4:]],True)
EX=[(1330,615,1530,650),(1520,960,1606,1000),(326,305,445,415),(1125,630,1200,705),(805,435,832,465),(680,570,706,600),(815,525,845,550),(1430,838,1460,868),(1540,1230,1670,1275),(425,100,510,190)]
B=[b for b in B if not any(x0*K<b[0]<x1*K and y0*K<b[1]<y1*K for x0,y0,x1,y1 in EX)]
B=[b for b in B if min(b[2],b[3])>3.2*PX or (b[5]+b[6]+b[7])/3>150]
for h in [(77,1432,28,48,15,190,215,235),(540,414,30,116,20,205,212,220),(640,668,48,60,18,205,208,210),(599,501,28,44,18,120,130,215)]: add(list(h),True)
for b in B: add(b)
# arbres
g=((lab[...,1]-128<-2)&(lab[...,0]*100/255<43)|(lab[...,0]*100/255<24)).astype(np.uint8)&valid
g[road>0]=0; g[occ>0]=0; g=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(7,7))); 
dt=cv2.distanceTransform(g,2,5); Tn=[]; d=dt.copy()
while len(Tn)<900:
    y,x=np.unravel_index(d.argmax(),d.shape); r=d[y,x]
    if r<1.5*PX: break
    r=min(r,5.5*PX); Tn.append([int(x),int(y),round(float(r),1)]); cv2.circle(d,(int(x),int(y)),int(r*1.25),0,-1)
# classes de sol
grass=((lab[...,1]-128<-3)).astype(np.uint8)*255&(valid*255); grass=cv2.GaussianBlur(grass,(0,0),5)
grass[road>0]=0
json.dump(dict(size=[m.shape[1],m.shape[0]],px=PX,K=K,roads=[dict(p=[[x*K,y*K] for x,y in p],w=w,t=t) for p,w,t in R],b=keep,trees=Tn),open(D+'/map.json','w'))
v=cv2.GaussianBlur(cv2.morphologyEx(cv2.copyMakeBorder(valid*255,150,150,150,150,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(61,61))),(0,0),12)
v=((v>120)*255).astype(np.uint8); cv2.imwrite(D+'/valid.png',v); cv2.imwrite(D+'/grass.png',grass)
o=m.copy()//2+60
for b in keep: cv2.fillPoly(o,[np.int32(cv2.boxPoints(((b[0],b[1]),(b[2],b[3]),b[4])))],b[7:4:-1]); cv2.polylines(o,[np.int32(cv2.boxPoints(((b[0],b[1]),(b[2],b[3]),b[4])))],True,(0,0,255),2)
for x,y,r in Tn: cv2.circle(o,(x,y),int(r),(40,160,40),2)
o[road>0]=o[road>0]//2+np.array([100,60,20],np.uint8)
print(len(keep),len(Tn))

v0=cv2.resize(grass,None,fx=1,fy=1)
P=150; h_,w_=v.shape; rng=np.random.default_rng(3)
def noise(sig): 
    a=cv2.GaussianBlur(rng.normal(0,1,(h_,w_)).astype(np.float32),(0,0),sig); return (a/a.std())[...,None]
base=np.array([203,143,98.])+noise(14)*6+noise(2)*4
gr=np.array([112,152,74.])+noise(10)*9+noise(2)*7
gm=np.zeros((h_,w_),np.float32); gm[P:-P,P:-P]=grass/255.; gm=np.clip((cv2.GaussianBlur(gm,(0,0),3)-.35)*3,0,1)[...,None]
G=base*(1-gm)+gr*gm
for p,w,t in R:
    q=[np.int32(np.array(p)*K+P)]; 
    a=np.zeros((h_,w_),np.float32); cv2.polylines(a,q,False,1.,int((w+2)*PX)); a=cv2.GaussianBlur(a,(0,0),2)[...,None]; G=G*(1-a)+(np.array([176,118,78])+noise(3)*4)*a
for p,w,t in R:
    q=[np.int32(np.array(p)*K+P)]
    c=np.array([92,94,104.]) if t=='asphalt' else np.array([238,192,150.])
    a=np.zeros((h_,w_),np.float32); cv2.polylines(a,q,False,1.,int((w-1)*PX)); a=cv2.GaussianBlur(a,(0,0),1.2)[...,None]; G=G*(1-a)+(c+noise(2)*3)*a
    if t=='asphalt':
        pts=np.array(p)*K+P; L=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]
        for s0 in np.arange(0,L[-1],30): 
            e=[tuple(int(np.interp(z,L,pts[:,i])) for i in (0,1)) for z in (s0,s0+14)]; cv2.line(G,e[0],e[1],(240,240,235),2,cv2.LINE_AA)
cv2.imwrite(D+'/js/ground.jpg',cv2.resize(np.clip(G,0,255).astype(np.uint8)[...,::-1],None,fx=1.33,fy=1.33,interpolation=cv2.INTER_CUBIC),[1,93])
cs,_=cv2.findContours(v,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea)[:,0].astype(float)
k=41; c=np.stack([nd.uniform_filter1d(c[:,i],k,mode='wrap') for i in (0,1)],1)[::8]-P
M=json.load(open(D+'/map.json')); M['slab']=c.round(1).tolist(); M['P']=P
ing=lambda x,y: v[int(np.clip(y+P,0,h_-1)),int(np.clip(x+P,0,w_-1))]>0
json.dump(M,open(D+'/js/map.json','w')); print(len(c))

bad=[(round(b[0]),round(b[1])) for b in keep if (lambda t:(t&(road>0)).sum()>.25*t.sum())(cv2.fillPoly(np.zeros_like(road),[np.int32(cv2.boxPoints(((b[0],b[1]),(b[2],b[3]),b[4])))],1)>0)]
print('sur route:',bad)
