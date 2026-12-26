import numpy as np
from m3 import cfit,rfit,P as P0,n,A
def fold(P,c,N,ph):
    q=P[:,:2]-c;r=np.hypot(*q.T);t=np.degrees(np.arctan2(q[:,1],q[:,0]));a=(t-ph+180/N)%(360/N)-180/N;return r,a
def phase(k,c,N):
    q=P0[k,:2]-c;r=np.hypot(*q.T);t=np.arctan2(q[:,1],q[:,0]);return np.degrees(np.angle((A[k]*(r-r.mean())*np.exp(1j*N*t)).sum()))/N
hz=abs(n[:,2])<.12;z=P0[:,2]
r0=np.hypot(P0[:,0],P0[:,1])
ct=np.array([.045,.006]);k=hz&(z>2)&(z<4)&(r0>27);tp=phase(k,ct,13);print('tooth phase',tp)
r,a=fold(P0,ct,13,tp)
print('TOOTH outline: angle(+-) -> r')
for b in np.arange(0,13.9,.4):
    o=[np.median(r[k&(abs(a-s*b)<.12)]) for s in(1,-1)];o2=[np.median(r[hz&(r0>27)&(abs(a-s*b)<.2)&((z<1.6)|(z>4.2))]) if b>4 else 0 for s in(1,-1)];print('%.1f: %.3f %.3f | %.3f %.3f'%(b,*o,*o2))
print('halfwidth at r (mm)')
for ro in np.arange(29,36,.5):
    kk=k&(abs(r-ro)<.05);x=r*np.sin(np.radians(a));print('%.1f: %.3f %.3f'%(ro,np.median(x[kk&(a>0)]),np.median(x[kk&(a<0)])),end='  ')
# seat arc
RP=15.875/2/np.sin(np.pi/13)
av=np.where(a>0,a-180/13,a+180/13);x=r*np.cos(np.radians(av));y=r*np.sin(np.radians(av))
for lim in(28.6,29,29.5,30,30.5,31):print('\nseat',lim,cfit(np.c_[x,y][k&(r<lim)]),end='')
print('\nvalley: d from roller centre',RP)
for s,nm in((1,'top'),(-1,'bot')):
    m=(n[:,2]*s>.2)&(n[:,2]*s<.96)&(r>24)&(r<31)&(np.hypot(x-RP,y)<9)&((z>4) if s>0 else (z<1.8))
    ps=np.degrees(np.arctan2(y,RP-x))
    for d in np.arange(4.8,8.2,.2):
        dd=np.hypot(x-RP,y);print(nm,'%.1f'%d,[round(float(np.median(z[m&(abs(dd-d)<.05)&(abs(abs(ps)-p)<5)])),2) if (m&(abs(dd-d)<.05)&(abs(abs(ps)-p)<5)).sum()>5 else None for p in(0,15,30,45,60)])
# spline
cs=np.array([-.015,-.011]);k=hz&(z>1.5)&(z<7.3)&(r0<14);sp=phase(k,cs,15);print('spline phase',sp);r,a=fold(P0,cs,15,sp)
for b in np.arange(0,12.1,.5):print('%.1f: %.3f %.3f'%(b,*[np.median(r[k&(abs(a-s*b)<.1)]) for s in(1,-1)]),end='  ')
print()
for ro in np.arange(11.1,12.6,.1):
    kk=k&(abs(r-ro)<.03);print('%.1f: %.3f %.3f'%(ro,np.median(a[kk&(a>0)]),np.median(a[kk&(a<0)])),end='  ')
print('\nchamfer in groove & on crest vs r')
for ro in np.arange(11,13.6,.1):
    o=[]
    for s in(1,-1):
        kk=(abs(r-ro)<.03)&(n[:,2]*s>.3)&((z>7.5) if s>0 else (z<1.3));o.append(np.median(z[kk]) if kk.sum()>3 else np.nan)
    print('%.1f:%.2f/%.2f'%(ro,*o),end='  ')
print('\nboss edge/fillet')
for ro in np.arange(16.5,18.3,.05):
    kk=(abs(r0-ro)<.02)&(n[:,2]>.05);print('%.2f:%.2f'%(ro,np.median(z[kk]) if kk.sum() else np.nan),end='  ')
print()
for zz in np.arange(5.8,8.85,.1):
    kk=(abs(z-zz)<.03)&(r0>16.5)&(r0<17.9);print('z%.1f:%.2f'%(zz,np.median(r0[kk])),end='  ')
