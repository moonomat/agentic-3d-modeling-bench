import numpy as np
exec(open('m1.py').read().split('print(\'area')[0].split('np.savez')[1].split('\n',1)[1])
z=np.load('tri.npz');c,n,A=z['c'],z['n'],z['A'];C=np.load('ctr.npy')
P=c.copy();P[:,:2]-=C;r=np.hypot(P[:,0],P[:,1]);th=np.degrees(np.arctan2(P[:,1],P[:,0]))
hz=abs(n[:,2])<.1
print('holes')
H=[]
for a0 in range(-150,211,45):
    a0+= -0
    for a in [((a0+180)%360)-180]:
        pass
k=hz&(P[:,2]>1.5)&(P[:,2]<4.3)&(r>19)&(r<26)
hs,_=np.histogram(th[k],bins=360,range=(-180,180))
for a in np.arange(-148,180,45):
    dd=abs((th-a+180)%360-180)<12
    x,y,R,s,m=rfit(P[k&dd,:2]);H.append((x,y));print(round(a),'r %.3f ang %.3f R %.3f std %.3f n %d'%(np.hypot(x,y),np.degrees(np.arctan2(y,x)),R,s,m))
H=np.array(H);print('hole pcd fit',rfit(H))
# hole chamfer profile
q=np.concatenate([np.c_[np.hypot(P[:,0]-x,P[:,1]-y),P[:,2]] for x,y in H])
for z0 in list(np.arange(0,1.0,.1))+list(np.arange(4.8,6,.1)):
    kk=(abs(q[:,1]-z0)<.05)&(q[:,0]<4.5);w=q[kk,0];print('hz %.1f'%z0,np.round(np.percentile(w,[2,25,50,75]),3))
# phases by fourier with refined centre: spline
k=hz&(r<15)&(P[:,2]>1.5)&(P[:,2]<7.5)
print('bore r pct',np.percentile(r[k],[.5,2,10,50,90,98,99.5]))
h,_=np.histogram(th[k],bins=3600,range=(-180,180),weights=A[k]*(r[k]-r[k].mean()))
F=abs(np.fft.rfft(h));print('spline freq',np.argsort(-F[1:60])[:6]+1)
kt=hz&(r>27);h,_=np.histogram(th[kt],bins=3600,range=(-180,180),weights=A[kt]*(r[kt]-r[kt].mean()))
F=np.fft.rfft(h);print('teeth freq',np.argsort(-abs(F[1:60]))[:4]+1)
def phase(ka,N,m=1): # maximise cos: angle of max r
    s=(A[ka]*(r[ka]-r[ka].mean())*np.exp(1j*N*np.radians(th[ka]))).sum();return np.degrees(np.angle(s))/N
print('tooth phase',phase(kt,13))
def radial(name,mask,rs,zs):
    print(name)
    for ro in rs:
        o=[]
        for s in(1,-1):
            kk=mask&(abs(r-ro)<.1)&(n[:,2]*s>.05);o.append(np.median(P[kk,2]) if kk.sum()>3 else np.nan)
        print('%.1f:%.2f/%.2f'%(ro,*o),end='  ')
    print()
tp=phase(kt,13)
d=lambda c0,N:(th-c0+180/N)%(360/N)-180/N
ad=abs(d(tp,13))
radial('tooth centre',ad<1,np.arange(24,37,.5),0)
radial('valley centre',ad>360/26-1,np.arange(20,30,.25),0)
hp=np.degrees(np.arctan2(H[:,1],H[:,0]))[0]
radial('between holes',abs(d(hp,8))>14,np.arange(10,24,.25),0)
np.save('ph.npy',[tp,hp])
