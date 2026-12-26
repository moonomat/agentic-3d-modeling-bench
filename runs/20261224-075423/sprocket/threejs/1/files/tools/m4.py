import numpy as np
from m1 import sl,P,N,F,circ
print('\n=====')
C=np.array([-.002,.495]);p=P-[C[0],C[1],0]; r=np.hypot(p[:,0],p[:,1]);a=np.degrees(np.arctan2(p[:,1],p[:,0]))
print('hub r profile z, r (outer)')
for z in np.arange(5.7,8.9,.1):
    k=(abs(p[:,2]-z)<.02)&(r>14)&(r<18.6); 
    if k.sum()>5: print(round(z,2),np.round(np.percentile(r[k],[5,50,95]),3))
print('top z vs r near hub fillet and inner chamfer')
for R in np.r_[np.arange(12,14.6,.15),np.arange(16.4,18.8,.15)]:
    k=(abs(r-R)<.03)&(N[:,2]>.2)&(p[:,2]>5);b=(abs(r-R)<.03)&(N[:,2]<-.2)&(p[:,2]<3)
    print(round(R,2),np.round(np.median(p[k,2]),3) if k.any() else None,np.round(np.median(p[b,2]),3) if b.any() else None)
# spline
for z in (1.5,3,4.5,7):
    q=sl(z)-C;qr=np.hypot(*q.T);qa=np.degrees(np.arctan2(q[:,1],q[:,0]));k=(qr<13.5)
    qr,qa=qr[k],qa[k]; m=(qr>11.3)&(qr<12.2); ps=np.degrees(np.angle(np.exp(2j*np.pi*qa[m]/24).mean()))*24/360
    f=((qa-ps+12)%24)-12
    print('z',z,'phase',ps)
    for t in np.arange(-12,12,.75):
        k=(f>=t)&(f<t+.75); print(round(t+.37,2),np.round([np.median(qr[k]),qr[k].std()],3),end=' ; ')
    print()
    for R in np.arange(11.1,12.6,.1):
        k=abs(qr-R)<.04; print(round(R,2),np.round([np.radians(np.median(f[k&(f>0)]))*R,np.radians(-np.median(f[k&(f<0)]))*R],3),end=' ; ')
    print()
# hole chamfer
q=np.array([[20.793,-4.064],[17.932,11.77],[4.75,21.107],[-11.216,18.225],[-20.1,5.01],[-17.468,-10.762],[-4.427,-20.161],[11.556,-17.3]])
o=[]
for h in q: o.append(np.c_[np.hypot(P[:,0]-h[0],P[:,1]-h[1]),P[:,2],N[:,2]])
o=np.concatenate(o)
print('hole chamfer')
for R in np.arange(2.52,3.6,.08):
    t=(abs(o[:,0]-R)<.03);print(round(R,2),np.round([np.median(o[t&(o[:,2]>.2),1]),np.median(o[t&(o[:,2]<-.2),1])],3))
