import numpy as np
d=np.load('scan.npz');v=d['v']*1e3;f=d['f']
t=v[f];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);A=np.linalg.norm(n,axis=1)/2+1e-15;n=n/(2*A[:,None]);c=t.mean(1)
np.savez('tri.npz',c=c,n=n,A=A)
def cfit(p):
    M=np.c_[2*p,np.ones(len(p))];s=np.linalg.lstsq(M,(p**2).sum(1),rcond=None)[0];return s[0],s[1],np.sqrt(s[2]+s[0]**2+s[1]**2)
def rfit(p):
    for _ in range(6):
        x,y,r=cfit(p);e=np.hypot(p[:,0]-x,p[:,1]-y)-r;k=abs(e)<max(3*np.median(abs(e)),.005);p=p[k]
    return x,y,r,np.std(e[k]),len(p)
print('area',A.sum(),'bbox',v.min(0),v.max(0))
for s in(1,-1):
    k=n[:,2]*s>.995;h,e=np.histogram(c[k,2],bins=np.arange(-.2,9,.02),weights=A[k])
    for i in np.argsort(-h)[:8]:print(s,'z',round(e[i],2),round(h[i],1))
r=np.hypot(c[:,0],c[:,1]);hz=abs(n[:,2])<.1
k=hz&(c[:,2]>6.8)&(c[:,2]<8.2)&(r>15);print('boss',rfit(c[k,:2]))
# plane tilt
for s,z0 in((1,8.8),(1,5.8),(-1,0)):
    k=(n[:,2]*s>.995)&(abs(c[:,2]-z0)<.15)
    M=np.c_[c[k,:2],np.ones(k.sum())];q=np.linalg.lstsq(M,c[k,2],rcond=None)[0];e=c[k,2]-M@q;print('plane',s,q,e.std())
# holes
import math
cx,cy=rfit(c[hz&(c[:,2]>6.8)&(c[:,2]<8.2)&(r>15),:2])[:2]
k=hz&(c[:,2]>2)&(c[:,2]<4)&(r>19)&(r<26)
P=c[k];th=np.degrees(np.arctan2(P[:,1]-cy,P[:,0]-cx))
h,_=np.histogram(th,bins=72,range=(-180,180));print(h)
np.save('ctr.npy',[cx,cy])
