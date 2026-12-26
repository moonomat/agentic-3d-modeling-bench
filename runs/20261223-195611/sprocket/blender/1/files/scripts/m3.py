import numpy as np
def cfit(p):
    M=np.c_[2*p,np.ones(len(p))];s=np.linalg.lstsq(M,(p**2).sum(1),rcond=None)[0];return s[0],s[1],np.sqrt(s[2]+s[0]**2+s[1]**2)
def rfit(p,K=8):
    for _ in range(K):
        x,y,r=cfit(p);e=np.hypot(p[:,0]-x,p[:,1]-y)-r;k=abs(e)<max(3*np.median(abs(e)),.005);p=p[k]
    return tuple(np.round((x,y,r,np.std(e[k])),4))+(len(p),)
z=np.load('tri.npz');c,n,A=z['c'],z['n'],z['A'];C=np.load('ctr.npy')
P=c.copy();P[:,:2]-=C;r=np.hypot(P[:,0],P[:,1]);th=np.degrees(np.arctan2(P[:,1],P[:,0]))
hz=abs(n[:,2])<.12;mid=(P[:,2]>2)&(P[:,2]<4)
# iterate center by symmetric fitting: minimise angular-fold variance. Fit harmonic: r_bin(theta) vs shift
def symcenter(k,N,ctr=(0,0)):
    ctr=np.array(ctr,float);q=P[k,:2];w=A[k]
    def cost(cc,full=False):
        d=q-cc;rr=np.hypot(*d.T);t=np.degrees(np.arctan2(d[:,1],d[:,0]))
        ph=(t%(360/N));b=(ph/(360/N)*180).astype(int)%180
        s=np.bincount(b,w,180);m=np.bincount(b,w*rr,180)/np.maximum(s,1e-9)
        return (w*(rr-m[b])**2).sum()/w.sum()
    st=.2
    while st>.002:
        best=min(((cost(ctr+st*np.array(o)),o) for o in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)]),key=lambda x:x[0])
        if best[1]==(0,0): st/=2
        else: ctr=ctr+st*np.array(best[1])
    return ctr,np.sqrt(cost(ctr))
print('teeth sym',symcenter(hz&mid&(r>27),13))
for N in(14,15,16):print('spline sym',N,symcenter(hz&(P[:,2]>2)&(P[:,2]<7)&(r<14),N))
rad=np.abs((n[:,0]*P[:,0]+n[:,1]*P[:,1])/r)
print('valley bottoms',rfit(P[hz&mid&(r>27)&(r<28.6)&(rad>.99),:2]))
print('tips',rfit(P[hz&mid&(r>34.8)&(rad>.97),:2]))
k=hz&(r<14)&(P[:,2]>2)&(P[:,2]<7)&(rad>.99)
print('spl crest',rfit(P[k&(r<11.4),:2]),'root',rfit(P[k&(r>12.2),:2]))
# chamfer cones centers
for nm,k in (('bore ch top',(n[:,2]>.3)&(n[:,2]<.9)&(r<13)&(P[:,2]>8.3)&(P[:,2]<8.6)),('bore ch bot',(n[:,2]<-.3)&(n[:,2]>-.9)&(r<13.2)&(P[:,2]>.25)&(P[:,2]<.35)),
 ('tooth bevel top',(n[:,2]>.5)&(r>31)&(abs(P[:,2]-5.3)<.03)),('tooth bevel bot',(n[:,2]<-.5)&(r>31)&(abs(P[:,2]-.5)<.03))):print(nm,rfit(P[k,:2]))
# hole centres at two heights
for a in np.arange(-148,180,45):
    dd=abs((th-a+180)%360-180)<12;o=[]
    for z0 in(1.2,4.4):o.append(rfit(P[hz&(r>18)&(r<26)&dd&(abs(P[:,2]-z0)<.4),:2])[:2])
    print(o)
# boss centre at heights
for z0 in(7,7.7,8.3):print('boss',rfit(P[hz&(r>16.5)&(r<17.3)&(abs(P[:,2]-z0)<.3),:2]))
