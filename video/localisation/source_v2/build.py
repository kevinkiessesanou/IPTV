import cv2,numpy as np,json,sys,math
from multiprocessing import Pool
from scipy import ndimage as nd
from shapely.geometry import LineString,Polygon,Point,box,MultiPolygon
from shapely.ops import unary_union,polygonize,nearest_points
from shapely import affinity
from shapely.strtree import STRtree
REF,LOC,OUT=sys.argv[1:4]; rng=np.random.default_rng(5)
T=np.load(REF+'/T.npy'); Ti=np.linalg.inv(T); PX=3.33; OX,OZ=1300,1000
def m2w(p): p=np.asarray(p,float); return (p-[OX,OZ])/PX           # mosaïque 1 -> mètres
def d2w(p): p=np.asarray(p,float)*1.0166/.5427; return m2w(p@Ti[:2,:2].T+Ti[:2,2])
K=2777/1800
def th(p): return m2w(np.asarray(p,float)*K)
w2c=lambda p:((np.asarray(p,float)*PX+[OX,OZ])@T[:2,:2].T+T[:2,2])   # mètres -> pixels city.png
# ------------------------------------------------------------------ routes
def smooth(P,n=3):
    P=np.asarray(P,float)
    for _ in range(n):
        if len(P)<3: break
        Q=[P[0]]
        for a,b in zip(P,P[1:]): Q+= [a*.75+b*.25,a*.25+b*.75]
        Q.append(P[-1]); P=np.array(Q)
    return P
R=[]
N2=np.vstack([d2w([(1512,520),(1475,622),(1436,725),(1395,835),(1376,890),(1364,985)]),th([(1405,470),(1412,560),(1420,700),(1432,790),(1447,900),(1475,1040),(1540,1190),(1600,1310),(1640,1390)]),d2w([(1560,1640),(1640,1800),(1695,1875),(1780,2050)])])
R.append((N2,10.5,'n2'))
MAIN=np.vstack([th([(1432,790),(1340,745),(1250,712),(1130,665),(1010,612),(880,570),(765,512),(620,462),(480,405),(345,352),(230,305),(110,258)]),d2w([(605,828),(508,780),(405,745)])]); R.append((MAIN,8.5,'main'))
NS=np.vstack([d2w([(1105,215),(1060,330),(1020,435),(970,560),(932,648),(912,697),(852,853)]),th([(345,352),(300,470),(255,600),(200,730),(150,865),(118,935),(85,1010)]),d2w([(672,1300)])]); R.append((NS,8.5,'main'))
S_=[([(318,128),(380,155),(525,212),(648,268),(800,345),(950,405),(1020,435),(1190,498),(1365,565),(1475,622)],8),([(345,100),(560,188),(750,268),(805,140)],7),
([(410,35),(345,100),(318,128),(290,230),(265,398),(240,520),(226,605),(190,680),(98,838)],7.5),([(380,155),(370,250),(352,404),(341,480),(330,578),(318,650),(318,800),(300,850),(265,912)],7),
([(185,392),(265,398),(352,404),(440,420),(507,436)],6.5),([(375,232),(497,278)],6),([(525,212),(497,278),(470,370),(440,420)],6),([(580,238),(540,360),(497,470),(437,614)],6.5),([(648,268),(595,425),(555,492),(493,636)],6.5),
([(595,428),(738,492)],6),([(341,480),(430,470),(492,484)],6),([(497,466),(555,492),(615,520),(711,561),(870,622),(934,648)],6.5),([(330,578),(437,614),(493,636),(555,664)],6.5),
([(800,345),(738,492),(711,561),(662,686),(605,828),(562,935),(520,1031),(440,1240),(400,1308),(380,1365)],7),([(615,520),(555,664),(508,780)],6.5),([(226,605),(318,650),(420,690),(405,745),(372,828),(338,935)],7),([(318,803),(372,828)],6),
([(72,838),(98,845),(180,875),(265,912),(338,935),(470,998),(520,1031)],7),([(548,802),(505,900),(470,998)],6.5),([(872,150),(840,243),(800,345)],6.5),([(975,185),(935,290),(840,243)],6),([(862,180),(960,218)],6),
([(1035,200),(1000,300),(950,405),(910,510),(870,622),(828,730),(790,830),(852,853)],6.5),([(912,697),(1000,730),(1130,778),(1190,802),(1374,886)],7),([(1245,340),(1190,498)],6),([(1212,506),(1168,665),(1130,778),(1060,942),(1030,1008),(985,1120),(940,1232)],6.5),
([(1190,802),(1150,920),(1100,1030),(1060,1130),(1000,1270),(955,1395),(928,1446)],6.5),([(852,853),(990,910),(1060,942)],6),([(1165,1060),(1130,1165),(1080,1290),(1015,1440)],6.5),
([(765,892),(735,970),(700,1060),(670,1115),(630,1106),(620,1052),(580,1028),(522,1026)],6),([(562,950),(610,962),(652,992)],5.5),([(520,1031),(600,1170),(650,1240),(686,1278)],6),([(748,1155),(800,1180),(890,1207),(940,1232)],6),([(935,1085),(890,1207)],5.5),
([(682,1276),(755,1290),(890,1352)],6),([(910,1290),(890,1352),(860,1412)],5.5),([(870,1276),(912,1290),(985,1312)],5.5),([(672,1300),(720,1345),(770,1385),(860,1414),(928,1446)],6),([(720,1345),(688,1408),(650,1440),(730,1560)],6),([(688,1408),(728,1440)],5.5),
([(195,1150),(330,1195),(440,1240),(530,1290),(618,1356),(672,1300)],6.5),([(618,1356),(650,1440)],6),([(310,925),(300,1015),(262,1130),(230,1220)],6),([(120,930),(170,965),(240,985),(300,1015),(370,1050),(345,1130),(330,1195)],6),([(170,965),(140,1080)],5.5),([(240,985),(205,1100)],5.5),
([(1436,735),(1540,785),(1620,812),(1770,865),(1740,930),(1700,1000),(1688,1060),(1720,1085)],6.5),([(1390,852),(1495,890),(1540,785)],6),([(1602,806),(1560,900),(1530,985),(1500,1080),(1445,1140),(1378,1205)],6.5),([(1368,962),(1530,1010)],6),([(1500,1080),(1570,1110),(1690,1155)],6.5),([(1130,1165),(1175,1250),(1290,1290),(1402,1338)],6),([(1428,1345),(1540,1275),(1690,1230)],6)]
for p,w in S_: R.append((d2w(p),w,'st'))
R=[(smooth(p,2),w,t) for p,w,t in R]
# raccorde les extrémités aux voies voisines
for i,(p,w,t) in enumerate(R):
    if t=='n2': continue
    oth=unary_union([LineString(q) for j,(q,_,_) in enumerate(R) if j!=i])
    for e in (0,-1):
        a=Point(p[e]); d=oth.distance(a)
        if .05<d<16: b=nearest_points(a,oth)[1]; q=np.array([[b.x,b.y]]); p=np.vstack([q,p]) if e==0 else np.vstack([p,q])
    R[i]=(p,w,t)
# zone réellement cartographiée
city=cv2.imread(REF+'/city.png'); v=(city.sum(2)>0).astype(np.uint8); v=cv2.morphologyEx(v,cv2.MORPH_OPEN,np.ones((61,61))); v=cv2.morphologyEx(v,cv2.MORPH_CLOSE,np.ones((61,61)))
cs,_=cv2.findContours(v,0,2); cc=max(cs,key=cv2.contourArea)[:,0].astype(float)
Tm=T@np.array([[PX,0,OX],[0,PX,OZ],[0,0,1]]); Tw=np.linalg.inv(Tm); c2w=lambda p:np.asarray(p,float)@Tw[:2,:2].T+Tw[:2,2]
known=Polygon(c2w(cc)).buffer(0).simplify(2)
# prolongement du quadrillage autour (arrière-plan)
an=math.radians(21.6); u=np.array([math.cos(an),math.sin(an)]); q=np.array([-u[1],u[0]]); C0=d2w([(828,922)])[0]
coun=Polygon(d2w([(1060,1420),(1200,1230),(1400,1330),(1500,1250),(1760,1150),(1800,900),(2900,800),(2900,3000),(900,3000),(700,1600)]))
CC=d2w([(850,900)])[0]; disc=Point(*CC).buffer(1500); ext=disc.difference(known.buffer(6)).difference(coun)
Eg=[]
for k in range(-26,27): Eg.append((LineString([C0+u*k*66-q*1800,C0+u*k*66+q*1800]),6))
for k in range(-14,15): Eg.append((LineString([C0+q*k*128-u*1800,C0+q*k*128+u*1800]),7))
EL=[]
for l,w in Eg:
    g=l.intersection(ext)
    for s in getattr(g,'geoms',[g]):
        if s.length>40: EL.append((np.array(s.coords),w,'ext'))
ALL=R+EL
roads=unary_union([LineString(p).buffer(w/2,cap_style=1,join_style=1) for p,w,t in ALL])
AUX=[LineString(d2w([(928,1446),(1015,1440)])),LineString(d2w([(730,1560),(928,1446)])),known.exterior]
lines=unary_union([LineString(p) for p,_,_ in ALL]+[disc.exterior]+AUX)
SW=1.9
rbuf=[LineString(p).buffer(w/2+SW,cap_style=1,join_style=1) for p,w,t in ALL]; rtr=STRtree(rbuf)
blocks=[]
for b in polygonize(lines):
    b=b.difference(unary_union([rbuf[i] for i in rtr.query(b)])).buffer(-1).buffer(1)
    for g in getattr(b,'geoms',[b]):
        if g.area>250: blocks.append(g)
print('routes',len(R),len(EL),'îlots',len(blocks))
# ------------------------------------------------------------------ images : végétation, toits
lab=cv2.cvtColor(city,cv2.COLOR_BGR2LAB).astype(np.float32); Ls=lab[...,0]*100/255; As=lab[...,1]-128; Bs=lab[...,2]-128
ok=(city.sum(2)>0)
grass=((As<-3)&ok).astype(np.uint8); tree=(((As<-2)&(Ls<41))|(Ls<23))&ok; tree=cv2.morphologyEx(tree.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(5,5)))
blueish=((Bs<-25)&(abs(As)<40)&(Ls>40)); 
from skimage.segmentation import felzenszwalb
SC=PX*.6
def seg(a):
    y0,x0=a; t=city[y0:y0+920,x0:x0+920]
    if (t.sum(2)>0).mean()<.05: return []
    t=cv2.resize(t,None,fx=1.6,fy=1.6,interpolation=3); s2=SC*1.6; f=cv2.bilateralFilter(t,9,40,7); s=felzenszwalb(f,scale=110,sigma=.7,min_size=70); lb=cv2.cvtColor(t,cv2.COLOR_BGR2LAB).astype(int); o=[]
    for i,sl in enumerate(nd.find_objects(s+1)):
        if sl is None: continue
        k=s[sl]==i; ar=k.sum()/s2**2
        if not 9<ar<900: continue
        l,a_,b_=[np.median(lb[sl][k][:,c]) for c in range(3)]; l=l*100/255; a_-=128; b_-=128
        if (a_<-7 and l<62) or l<34 or (a_>12 and b_>19 and 45<l<80): continue
        if (a_>35 and b_<20) or l>97: continue
        c,_=cv2.findContours(cv2.morphologyEx(k.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))),0,2)
        if not c: continue
        c=max(c,key=cv2.contourArea); r=cv2.minAreaRect(c); w,h=r[1]
        if min(w,h)<2.2*s2 or max(w,h)/min(w,h)>6 or cv2.contourArea(c)/(w*h)<.66: continue
        cx,cy=(r[0][0]+sl[1].start)/1.6,(r[0][1]+sl[0].start)/1.6
        if not(10<cx<910 and 10<cy<910) : continue
        col=np.median(t[sl][k],0); o.append([cx+x0,cy+y0,w/s2,h/s2,r[2],*col[::-1].tolist(),ar])
    return o
import os
if os.path.exists(OUT+'/rf.npy'): RF=np.load(OUT+'/rf.npy')
else:
    with Pool(4) as p: RF=sum(p.map(seg,[(y,x) for y in range(0,city.shape[0],900) for x in range(0,city.shape[1],900)],chunksize=1),[])
RF=np.array(RF); np.save(OUT+'/rf.npy',RF); 
PIN=[(275,143,34),(245,478,34),(214,632,34),(208,757,34),(1115,640,30),(1482,592,28),(1695,638,28),(1040,770,22),(877,707,16),(916,790,10),(72,1030,40),(320,1005,22),(340,1212,26),(338,1297,26),(1318,1058,14),(515,960,18),(470,885,12),(460,855,12),(1306,831,14),(1485,1610,22),(1530,1643,18),(1375,1540,30),(1732,1812,14),(1545,1165,10),(977,497,26)]
RD=RF[:,:2]*.5427/1.0166; RF=RF[[not any((x-a)**2+(y-b)**2<c*c for a,b,c in PIN) for x,y in RD]]
RW=c2w(RF[:,:2]);
# bâtiments repérés à la main (vignette mosaïque 1 : cx,cy,l,h,angle,couleur,type)
HB=[('ntic',*(np.array([128.5,1439.3])/K),22.6/K,28/K,15,(150,190,90)),('casc',1625,970,30,58,-6,(214,104,52)),('eben',1375,672,48,60,24,(196,196,192)),('resto',1075,690,64,32,22,(205,100,62)),('b',1232,772,34,70,22,(205,212,220)),
('b',1293,1190,50,80,22,(222,170,160)),('b',1328,1205,30,78,22,(230,195,130)),('b',1365,1222,40,78,22,(228,180,95)),('b',1300,948,44,36,22,(170,75,70)),('b',1285,1035,40,80,14,(186,95,100)),('b',1498,1262,34,64,-25,(125,64,58)),('mosq',708,595,16,40,18,(110,190,140)),('b',1230,630,38,34,22,(90,140,180)),('b',570,168,50,34,-28,(60,85,125)),
('bung',1712,850,24,76,-8,(214,118,60)),('bung',1743,868,24,76,-8,(214,118,60)),('mbc',640/K,668/K,48/K,60/K,18,(205,208,210)),('b',540/K,414/K,30/K,116/K,20,(205,212,220)),('b',77/K,1432/K,28/K,48/K,15,(175,200,222)),('b',599/K,501/K,28/K,44/K,18,(110,122,205))]
HW=[(n,*th([a,b]),w*K/PX,h*K/PX,an_,c) for n,a,b,w,h,an_,c in HB]
from shapely.geometry import box as _b
hp=[affinity.translate(affinity.rotate(_b(-w/2,-h/2,w/2,h/2),a),x,y) for n,x,y,w,h,a,c in HW]; hu=unary_union([p.buffer(1.2) for p in hp])
km_=[not hu.contains(Point(*p)) for p in RW]; RF,RW=RF[km_],RW[km_]
print('toits détectés',len(RF))
rt=STRtree([Point(*p) for p in RW])
def frac(poly,im):
    x0,y0=np.floor(w2c([poly.bounds[:2]])[0]).astype(int); x1,y1=np.ceil(w2c([poly.bounds[2:]])[0]).astype(int)
    if x0<0 or y0<0 or x1>=im.shape[1] or y1>=im.shape[0]: return 0
    m=np.zeros((y1-y0+1,x1-x0+1),np.uint8); cv2.fillPoly(m,[np.round(w2c(poly.exterior.coords)-[x0,y0]).astype(np.int32)],1); return float(im[y0:y1+1,x0:x1+1][m>0].mean()) if m.any() else 0
# ------------------------------------------------------------------ parcelles
def obb(p):
    r=p.minimum_rotated_rectangle; c=np.array(r.exterior.coords)[:4]; a,b=c[1]-c[0],c[2]-c[1]; la,lb=np.hypot(*a),np.hypot(*b)
    return (c.mean(0),a/la,la,b/lb,lb) if la>=lb else (c.mean(0),b/lb,lb,a/la,la)
def cut(p,A=430):
    if p.area<150: return []
    c,ax,l,bx,s=obb(p)
    if p.area<A*1.25 and l/s<2.1 or p.area<260: return [p]
    o=c+ax*l*rng.uniform(-.05,.05); big=4000; h=Polygon([o-bx*big,o+bx*big,o+bx*big+ax*big,o-bx*big+ax*big]); out=[]
    for g in (p.intersection(h),p.difference(h)):
        for z in getattr(g,'geoms',[g]):
            if z.geom_type=='Polygon': out+=cut(z,A)
    return out
OPEN={ 'terrain':(205,770),'bois1':(480,725),'chambre':(450,828),'ecole':(690,372),'champ1':(830,440),'champ2':(1070,500),'dreppnef':(1060,610),'bois2':(1290,700),'champ3':(1230,930),'stade':(1620,690),'cascades':(1480,1190),'marche':(420,915)}
OP={k:Point(*d2w([v])[0]) for k,v in OPEN.items()}
B=[];W=[];G=[];P=[];TR=[];openb=[]
PAL=[(196,198,200)]*5+[(176,170,160)]*3+[(158,104,78)]*3+[(208,196,170)]*3+[(128,88,70)]*2+[(120,150,190)]+[(150,175,150)]
rls=[LineString(p) for p,_,_ in ALL]; rlt=STRtree(rls); rdist=lambda q:rls[rlt.nearest(q)].distance(q)
def rectpoly(cx,cy,w,h,a): return affinity.translate(affinity.rotate(box(-w/2,-h/2,w/2,h/2),a),cx,cy)
occ=[]
POND=[Polygon(smooth(d2w(p),3)) for p in ([(1330,1480),(1400,1450),(1470,1490),(1510,1560),(1535,1640),(1500,1690),(1430,1740),(1370,1690),(1320,1600),(1330,1480)],[(1645,1650),(1690,1670),(1730,1740),(1700,1770),(1660,1720),(1645,1650)])]; POU=unary_union(POND).buffer(4)
def add(cx,cy,w,h,a,col,src): B.append([round(float(z),2) for z in (cx,cy,w,h,a)]+[int(z) for z in col]+[src])
def vegtrees(poly,dens=1):
    pass
for (n,x,y,w,h,a_,c) in HW: B.append([round(float(z),2) for z in (x,y,w,h,a_)]+list(c)+[n])
big=[(r,rectpoly(*p,r[2],r[3],r[4])) for r,p in zip(RF,RW) if r[8]>190]; bgt=STRtree([q for _,q in big]); hpt=STRtree(hp)
LANES=[]
def lanes(b):
    if b.area<11500: return [b]
    c,ax,l,bx,s_=obb(b); o=c+ax*l*rng.uniform(-.04,.04); L_=LineString([o-bx*500,o+bx*500]).intersection(b.buffer(2.5))
    if L_.length<12: return [b]
    LANES.append((L_,5)); out=[]
    for g in getattr(b.difference(LineString([o-bx*500,o+bx*500]).buffer(2.5+1.2)),'geoms',[b]):
        if g.area>200: out+=lanes(g)
    return out
nb=[]
for b in blocks:
    kn=known.intersects(b.centroid); nm=any(b.contains(p) for p in OP.values())
    if b.area<11500 or nm or b.intersects(POU) or b.contains(Point(HW[0][1],HW[0][2])): nb.append(b); continue
    if (frac(b,grass) if kn else 0)>.72: nb.append(b); continue
    nb+=lanes(b)
blocks=nb; ALL+=[(np.array(g.coords),w,'ext') for L_,w in LANES for g in getattr(L_,'geoms',[L_]) if g.geom_type=='LineString']; print('ruelles',len(LANES))
for b in blocks:
    kn=known.contains(b.centroid); name=next((k for k,p in OP.items() if b.contains(p)),None); inter=[RF[i].tolist()+RW[i].tolist() for i in rt.query(b) if b.contains(Point(*RW[i]))] if kn else []
    if name or b.area>12500 and not b.contains(Point(HW[0][1],HW[0][2])):
        openb.append((name or '',b))
        if name in('dreppnef','bois2','chambre','ecole','cascades','stade') : W.append(('c',np.array(b.exterior.coords)))
        for r in sorted(inter,key=lambda r:-r[8]):
            if name in('terrain','bois1','marche') and r[8]<20: continue
            q=rectpoly(r[9],r[10],r[2],r[3],r[4])
            if any(q.intersection(o).area>.15*q.area for o in occ[-60:]) or not b.contains(q.buffer(-.5)): continue
            if hu.intersects(q): continue
            occ.append(q); add(r[9],r[10],r[2],r[3],r[4],r[5:8],1)
        continue
    base=[b]; own=[]
    for i in hpt.query(b):
        if b.intersects(hp[i]): own.append((hp[i].buffer(1.6 if HW[i][0]=='ntic' else 3,join_style=2),None))
    for i in bgt.query(b):
        r,q=big[i]
        if b.contains(q.buffer(-1)) and not any(q.intersects(o) for o,_ in own): own.append((q.buffer(2.5,join_style=2),r))
    if own:
        z=b.difference(unary_union([o for o,_ in own])).buffer(-1.5).buffer(1.5); base=[g for g in getattr(z,'geoms',[z]) if g.area>120]
        for o,r in own:
            o=o.intersection(b)
            if r is not None: q=o.centroid; add(q.x,q.y,r[2],r[3],r[4],r[5:8],1)
            if o.geom_type=='Polygon' and r is not None: P.append(o); W.append(('p',np.array(o.exterior.coords)))
    inter=[r for r in inter if r[8]<=190]
    for p in sum([cut(g) for g in base],[]):
        if p.area<120 or p.intersection(POU).area>.2*p.area: continue
        P.append(p); vg=frac(p,grass) if kn else rng.uniform(0,.5); c,ax,l,bx,s=obb(p); ang=math.degrees(math.atan2(ax[1],ax[0])); inn=p.buffer(-.8); mine=[]
        rs=sorted([r for r in inter if p.contains(Point(r[9],r[10]))],key=lambda r:-r[8])[:4]
        for r in rs:
            w,h,a=r[2],r[3],r[4]; k=round((a-ang)/90); a2=ang+(a-ang-90*k)*.15; 
            if k%2: w,h=h,w
            w,h=min(w,l*.92),min(h,s*.92); q=rectpoly(r[9],r[10],w,h,a2)
            if not inn.contains(q):
                d=np.array([p.centroid.x-r[9],p.centroid.y-r[10]])
                for f in (.15,.3,.45,.6):
                    q2=rectpoly(r[9]+d[0]*f,r[10]+d[1]*f,w*(1-f*.3),h*(1-f*.3),a2)
                    if inn.contains(q2): break
                else: continue
                q=q2; r[9]+=d[0]*f; r[10]+=d[1]*f; w*=1-f*.3; h*=1-f*.3
            if any(q.intersection(o).area>.1*min(q.area,o.area) for o in mine): continue
            mine.append(q); add(r[9],r[10],w,h,a2,r[5:8],1)
        cov=sum(q.area for q in mine)/p.area
        if cov<.16 and (vg<.6 or not kn) and rng.uniform()<(.95 if kn else .85):
            for t in range(12):
                w,h=l*rng.uniform(.38,.55),s*rng.uniform(.38,.6); sx,sy=rng.choice([-1,1]),rng.choice([-1,1]); o=c+ax*sx*(l/2-w/2-1.1)+bx*sy*(s/2-h/2-1.1); q=rectpoly(*o,w,h,ang)
                if inn.contains(q) and not any(q.intersects(z) for z in mine): mine.append(q); add(*o,w,h,ang,PAL[rng.integers(len(PAL))],0); break
        # clôture + portail côté rue
        if vg<.8 or not kn:
            co=np.array(p.simplify(.4).exterior.coords); W.append(('p',co)); ds=[(rdist(Point(*((a+b_)/2))) if np.hypot(*(b_-a))>4 else 1e9) for a,b_ in zip(co,co[1:])]; i=int(np.argmin(ds)); G.append([len(W)-1,i])
        if not kn or vg>.12:
            for t in range(rng.integers(0,3) if not kn else rng.integers(0,2)):
                x,y=c+ax*rng.uniform(-.42,.42)*l+bx*rng.uniform(-.42,.42)*s
                if p.contains(Point(x,y)) and not any(z.distance(Point(x,y))<1.2 for z in mine): TR.append([x,y,rng.uniform(1.6,3.2)])
print('parcelles',len(P),'bâtiments',len(B),'clôtures',len(W))
# arbres réels
bm=np.zeros(city.shape[:2],np.uint8)
for b in B: cv2.fillPoly(bm,[np.int32(w2c(rectpoly(*b[:5]).exterior.coords))],1)
rm=np.zeros_like(bm)
for p,w,t in R: cv2.polylines(rm,[np.int32(w2c(p))],False,1,int((w+2.6)*SC))
t=tree.copy(); t[(bm>0)|(rm>0)]=0; dt=cv2.distanceTransform(t,2,5); lm=(dt==nd.maximum_filter(dt,7))&(dt>1.5*SC); ys,xs=np.where(lm); o=np.argsort(-dt[ys,xs]); taken=np.zeros_like(bm)
for i in o:
    y,x=ys[i],xs[i]
    if taken[y,x]: continue
    r=min(dt[y,x]/SC,5.2); wx,wy=c2w([[x,y]])[0]
    if POU.contains(Point(wx,wy)): continue
    TR.append([wx,wy,r]); cv2.circle(taken,(int(x),int(y)),int(r*SC*1.25),1,-1)
# campagne : arbres épars
kb=known.buffer(5)
for _ in range(5200):
    a,rr=rng.uniform(0,6.283),1800*math.sqrt(rng.uniform()); x,y=CC+rr*np.array([math.cos(a),math.sin(a)]); pt=Point(x,y)
    if not kb.contains(pt) and not POU.contains(pt) and (coun.contains(pt) or not disc.contains(pt)): TR.append([x,y,rng.uniform(2,4.6)])
print('arbres',len(TR))
# ------------------------------------------------------------------ carte de sol : R=distance route, V=herbe, B=AO
MP=.5; X0,Z0=CC[0]-1024,CC[1]-1024; N=4096; g=lambda p:((np.asarray(p,float)-[X0,Z0])/MP)
rmask=np.zeros((N,N),np.uint8)
import shapely
RU=unary_union([LineString(p).buffer(w/2,quad_segs=10) for p,w,t in ALL]).buffer(3.2,quad_segs=8).buffer(-3.2,quad_segs=8).simplify(.02)
sd=np.full((N,N),9.,np.float32); fill=np.zeros((N,N),np.uint8)
for pg in getattr(RU,'geoms',[RU]):
    f2=np.zeros_like(fill); cv2.fillPoly(f2,[np.int32(np.round(g(q.coords))) for q in [pg.exterior,*pg.interiors]],1); fill|=f2
    for q in [pg.exterior,*pg.interiors]:
        c=g(q.coords)
        for (ax_,ay_),(bx_,by_) in zip(c[:-1],c[1:]):
            i0,i1=int(max(0,min(ax_,bx_)-17)),int(min(N,max(ax_,bx_)+18)); j0,j1=int(max(0,min(ay_,by_)-17)),int(min(N,max(ay_,by_)+18))
            if i1<=i0 or j1<=j0: continue
            X_=np.arange(i0,i1,dtype=np.float32)[None]-ax_; Y_=np.arange(j0,j1,dtype=np.float32)[:,None]-ay_; vx,vy=bx_-ax_,by_-ay_
            t_=np.clip((X_*vx+Y_*vy)/(vx*vx+vy*vy+1e-9),0,1); np.minimum(sd[j0:j1,i0:i1],np.hypot(X_-t_*vx,Y_-t_*vy)*MP,out=sd[j0:j1,i0:i1])
nr=np.argwhere(sd<1.2); shapely.prepare(RU); fill[nr[:,0],nr[:,1]]=shapely.contains_xy(RU,nr[:,1]*MP+X0,nr[:,0]*MP+Z0)
sd=np.where(fill>0,-sd,sd)
Rc=np.clip((sd+8)/16*255,0,255)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32); cx=((xx*MP+X0)*PX+OX)*T[0,0]+T[0,2]; cy=((yy*MP+Z0)*PX+OZ)*T[1,1]+T[1,2]; cx,cy=cx.astype(np.float32),cy.astype(np.float32)
gk=cv2.remap(cv2.GaussianBlur(grass.astype(np.float32),(0,0),2.5),cx,cy,1,borderValue=-1); km=cv2.remap(cv2.GaussianBlur(v.astype(np.float32),(0,0),12),cx,cy,1)
def noise(s): 
    k=max(1,int(s)); n=rng.normal(0,1,(N//k+3,N//k+3)).astype(np.float32); n=cv2.resize(cv2.GaussianBlur(n,(0,0),1.2),(N,N),interpolation=3); return n/n.std()
cm=np.zeros((N,N),np.float32); cv2.fillPoly(cm,[np.int32(g(coun.exterior.coords))],1.); cv2.circle(cm2:=np.zeros_like(cm),tuple(int(z) for z in g(CC)),3000,1.,-1); cm=np.maximum(cm,1-cm2); cm=cv2.GaussianBlur(cm,(0,0),20)
gp=np.clip(.28+.16*noise(24)+.55*cm+.1*noise(5),0,1); Gc=np.clip(np.where(gk<0,gp,gk*km+gp*(1-km)),0,1)
for n_,b_ in openb:
    if n_ in('cascades','ecole','dreppnef'): m_=np.zeros((N,N),np.float32); cv2.fillPoly(m_,[np.int32(g(b_.exterior.coords))],1.); Gc=np.clip(Gc+cv2.GaussianBlur(m_,(0,0),6)*(.22+.16*noise(14)),0,1)
Gc=np.clip(cv2.GaussianBlur(Gc,(0,0),2.2),0,1)
# hauteur -> occlusion ambiante
hm=np.zeros((N,N),np.float32)
for x,y,r in TR: cv2.circle(hm,tuple(np.int32(g([x,y]))),max(1,int(r/MP*.9)),float(2.6+r),-1)
for b in B: cv2.fillPoly(hm,[np.int32(g(rectpoly(*b[:5]).exterior.coords))],3.8)
for k,c in W: cv2.polylines(hm,[np.int32(g(c))],True,1.9,1)
occl=np.zeros_like(hm)
for s,wg in ((1.2,.9),(3,1.),(7,1.1)): occl+=wg*cv2.GaussianBlur(hm,(0,0),s/MP)/(cv2.GaussianBlur(hm,(0,0),s/MP)+s*1.9)
ao=np.clip(1-.62*occl,.18,1)
cv2.imwrite(OUT+'/map.png',np.dstack([ao*255,Gc*255,Rc]).astype(np.uint8),[16,6])
pond=[np.array(p.exterior.coords).round(1).tolist() for p in POND]
L=dict(ntic=m2w([128.5,1439.3]).tolist(),casc=th([1625,970]).tolist(),eben=th([1375,672]).tolist(),lait=th([1138,688]).tolist(),mosq=th([708,595]).tolist(),mbc=th([398,402]).tolist(),sect=th([819,450]).tolist(),petisse=th([570,168]).tolist(),palm=m2w([121,1399]).tolist(),terrain=d2w([(205,770)])[0].tolist(),stade=d2w([(1665,690)])[0].tolist(),chambre=d2w([(425,805)])[0].tolist(),drep=d2w([(1110,630)])[0].tolist(),pool=th([1665,905]).tolist())
json.dump(dict(roads=[dict(p=p.round(2).tolist(),w=w,t=t) for p,w,t in ALL],b=B,walls=[[k,c.round(2).tolist()] for k,c in W],gates=G,trees=np.round(TR,2).tolist(),map=dict(x0=X0,z0=Z0,size=N*MP),pond=pond,L=L,cc=CC.tolist(),open=[[n,np.array(b.exterior.coords).round(1).tolist()] for n,b in openb]),open(OUT+'/city.json','w'))
# contrôle visuel
o=cv2.resize(city,None,fx=.6,fy=.6,interpolation=3)//2; f=lambda p:[np.int32(w2c(p)*.6)]
for p in P:
    if known.contains(p.centroid): cv2.polylines(o,f(p.exterior.coords),True,(0,220,255),1)
for b in B:
    if known.contains(Point(b[0],b[1])): cv2.fillPoly(o,f(rectpoly(*b[:5]).exterior.coords),b[7:4:-1])
for p,w,t in R+ALL[len(R)+len(EL):]: cv2.polylines(o,f(p),False,(70,70,75),int(w*SC*.6))
for x,y,r in TR: cv2.circle(o,tuple(f([[x,y]])[0][0]),int(r*SC*.6),(40,150,40),1)
for k,p in L.items(): c=tuple(f([p])[0][0]); cv2.circle(o,c,6,(0,0,255),-1); cv2.putText(o,k,c,0,.6,(255,255,255),2)
cv2.imwrite(OUT+'/dbg.jpg',o)
