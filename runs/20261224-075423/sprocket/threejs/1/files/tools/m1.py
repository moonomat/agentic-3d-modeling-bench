import numpy as np
d=np.load('/tmp/scan.npz');P,N,F=d['P'],d['N'],d['F']
def sl(z0):
    s=P[:,2][F]-z0; k=(s.min(1)<0)&(s.max(1)>0); T=P[F[k]]; s=s[k]; out=[]
    for a,b in((0,1),(1,2),(2,0)):
        m=(s[:,a]*s[:,b])<0; t=s[m,a]/(s[m,a]-s[m,b]); out.append(T[m,a]+t[:,None]*(T[m,b]-T[m,a]))
    return np.concatenate(out)[:,:2]
def circ(q):
    A=np.c_[2*q,np.ones(len(q))];s=np.linalg.lstsq(A,(q**2).sum(1),rcond=None)[0];r=np.sqrt(s[2]+s[0]**2+s[1]**2);e=np.hypot(*(q-s[:2]).T)-r;return s[0],s[1],r,e.std()
# planes: histogram of z for flat normals
u=N[:,2]>.99; h,e=np.histogram(P[u,2],np.arange(-.2,9,.05));print('up',[(round(e[i],2),h[i]) for i in range(len(h)) if h[i]>4000])
u=N[:,2]<-.99; h,e=np.histogram(P[u,2],np.arange(-.2,9,.05));print('dn',[(round(e[i],2),h[i]) for i in range(len(h)) if h[i]>4000])
q=sl(3.0); r=np.hypot(*q.T);print('r range',r.min(),r.max())
# centre from hub od at z=7.5
for z in (6.3,6.6,7,7.5,8,8.4,8.6): 
    q7=sl(z); r7=np.hypot(*q7.T); print('hub',z,circ(q7[r7>14.8]))
# holes
g=q[(r>16.5)&(r<24.8)]
a=np.arctan2(g[:,1],g[:,0]); 
from collections import defaultdict
hs=[];rem=g.copy()
while len(rem)>50:
    c=rem[0]; k=np.hypot(*(rem-c).T)<5.6; cc=circ(rem[k]); hs.append(cc); rem=rem[~k]
for h in hs: print('hole',np.round(h,3),'R',round(np.hypot(h[0],h[1]),3),'ang',round(np.degrees(np.arctan2(h[1],h[0]))%360,2))
print('hole pattern centre',circ(np.array(hs)[:,:2]))
for z in (.1,.2,.3,.5,.8,1.5,3,5,5.5,5.6,5.8,5.9,6): 
    qq=sl(z);h=hs[0];k=np.hypot(qq[:,0]-h[0],qq[:,1]-h[1])<3.4;print(z,circ(qq[k])[2] if k.sum()>9 else None, end=' | ')
np.save('/tmp/s3.npy',q)
