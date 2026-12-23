import cv2,numpy as np,glob,json,sys
D=sys.argv[1]
fs=sorted(glob.glob(D+'/fr/*.png')); sift=cv2.SIFT_create(4000)
mask=np.zeros((1600,720),np.uint8); mask[300:1270]=255
mask[300:520,600:]=0; mask[1010:,580:]=0; mask[1215:,:290]=0
def feat(f):
    im=cv2.imread(f); return im,*sift.detectAndCompute(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),mask)
F=[feat(f) for f in fs]
bf=cv2.BFMatcher()
def rel(i,j): # j->i
    m=bf.knnMatch(F[j][2],F[i][2],k=2); g=[a for a,b in m if a.distance<.75*b.distance]
    if len(g)<12: return None,0
    A,inl=cv2.estimateAffinePartial2D(np.float32([F[j][1][a.queryIdx].pt for a in g]),np.float32([F[i][1][a.trainIdx].pt for a in g]),ransacReprojThreshold=3)
    return A,int(inl.sum()) if inl is not None else 0
H=[np.eye(3)]; log=[]
for j in range(1,len(fs)):
    best=(None,0,0)
    for i in range(max(0,j-3),j):
        A,n=rel(i,j)
        if n>best[1]*1.3: best=(A,n,i)
    A,n,i=best; log.append(n)
    if A is None: print('lost',j); A=np.eye(3)[:2]; i=j-1
    H.append(H[i]@np.vstack([A,[0,0,1]]))
print(log)
np.save(D+'/H.npy',np.array(H))
c=np.array([[0,300,1],[720,300,1],[720,1270,1],[0,1270,1]]).T
P=np.concatenate([(h@c)[:2].T for h in H]); mn,mx=P.min(0),P.max(0); print(mn,mx)
S=min(1.0,6000/max(mx-mn)); T=np.array([[S,0,-mn[0]*S],[0,S,-mn[1]*S],[0,0,1]]); sz=tuple(np.ceil((mx-mn)*S).astype(int))
acc=np.zeros((sz[1],sz[0],3),np.uint8); q=np.zeros((sz[1],sz[0]),np.float32)
er=cv2.erode(mask,np.ones((5,5)))
for k,h in enumerate(H):
    M=(T@h); s=np.hypot(M[0,0],M[1,0]); w=cv2.warpPerspective(F[k][0],M,sz,flags=cv2.INTER_AREA); m=cv2.warpPerspective(er,M,sz)>200
    r=1/s; u=m&(r>q*1.05); acc[u]=w[u]; q[u]=r
cv2.imwrite(D+'/mosaic.png',acc); np.save(D+'/T.npy',T); print(sz,S,[round(float(np.hypot(h[0,0],h[1,0])),3) for h in H[::12]])
