import numpy as np
from m1 import sl,circ,P,N,F
print('\n=====')
def plane(k):
    A=np.c_[P[k][:,:2],np.ones(k.sum())];s=np.linalg.lstsq(A,P[k][:,2],rcond=None)[0];return s,(P[k][:,2]-A@s).std()
r0=np.hypot(P[:,0],P[:,1]-.495)
print('bottom',plane((N[:,2]<-.99)&(P[:,2]<.15)&(r0<27)))
print('top',plane((N[:,2]>.99)&(abs(P[:,2]-5.85)<.15)&(r0<27)))
print('hub',plane((N[:,2]>.99)&(P[:,2]>8.6)))
q=np.load('/tmp/s3.npy')
# 13-fold centre: maximise harmonic consistency of teeth; use r(theta) on flanks
def prof(c,lo,hi,nb=3600):
    v=q-c;r=np.hypot(*v.T);k=(r>lo)&(r<hi);a=np.degrees(np.arctan2(v[k,1],v[k,0]))%360;return a,r[k]
def score(c,n,lo,hi):
    a,r=prof(c,lo,hi); per=360/n; p=a%per; b=(p/per*60).astype(int); t=0
    m=np.array([r[b==i].mean() for i in range(60)]);return ((r-m[b])**2).mean()**.5
for n,lo,hi in((13,25,31),):
    best=min(((score(np.array([x,y]),n,lo,hi),x,y) for x in np.arange(-.3,.5,.05) for y in np.arange(.2,.8,.05)));print(n,best)
for n in (13,14,15,16,17,18):
    print(n,score(np.array([0,.49]),n,10,13.5))
for z in(3,):
    a,r=prof(np.array([0,.495]),10,13.5);
    h=[r[(a>=i)&(a<i+.5)].mean() if ((a>=i)&(a<i+.5)).any() else 0 for i in np.arange(0,360,.5)]
    f=np.abs(np.fft.rfft(np.array(h)));print('dominant',np.argsort(f[2:60])[::-1][:6]+2)
print('spline r',r.min(),r.max())
k=np.hypot(q[:,0],q[:,1]-.495)
t=q[(k>12.4)&(k<13.5)];print('root circle',circ(t)); t=q[(k<11)];print('tip',circ(t))
# holes about centre
H=np.array([[20.793,-4.064],[17.932,11.77],[4.75,21.107],[-11.216,18.225],[-20.1,5.01],[-17.468,-10.762],[-4.427,-20.161],[11.556,-17.3]])
for c in([0,.495],[.285,.468]):
    v=H-c;print(c,np.hypot(*v.T).round(3),(np.degrees(np.arctan2(v[:,1],v[:,0]))%45).round(2))
