import numpy as np
from m1 import sl,P,N,F
print('\n=====')
C=np.array([-.002,.495])
# tooth phase
pts=P-[C[0],C[1],0]; r=np.hypot(pts[:,0],pts[:,1]); a=np.degrees(np.arctan2(pts[:,1],pts[:,0]))
q=sl(3.0)-C; qr=np.hypot(*q.T); qa=np.degrees(np.arctan2(q[:,1],q[:,0]))
per=360/13
def phase(aa,p): return np.degrees(np.angle(np.exp(2j*np.pi*aa/p).mean()))*p/360
# tooth: points on both flanks r in 29..33 mean phase is tooth centre
ph=phase(qa[(qr>29)&(qr<34)],per); print('tooth phase',ph)
ps=phase(qa[(qr>11.3)&(qr<12.2)],24); print('spline tooth phase',ps)
f=((qa-ph+per/2)%per)-per/2
print('valley r',np.median(qr[(abs(f)>per/2-.5)&(qr>25)]),'tip',np.median(qr[(abs(f)<1)&(qr>30)]))
print('flank: r, half-width mm L/R, std')
for R in np.arange(27.0,36.4,.4):
    k=abs(qr-R)<.1
    L=f[k&(f<0)];M=f[k&(f>0)]
    if len(L)and len(M): print(round(R,2),np.round([np.median(L),np.median(M),L.std(),M.std(), np.radians(np.median(M)-np.median(L))/2*R],3))
print('valley shape in local xy (valley at +x)')
fv=((qa-ph)%per)-per/2
x=qr*np.cos(np.radians(fv));y=qr*np.sin(np.radians(fv))
for Y in np.arange(-8,8.1,.5):
    k=(abs(y-Y)<.06)&(qr>25)
    if k.any(): print(round(Y,2),round(np.median(x[k]),3),round(x[k].std(),3))
from m1 import circ
for lim in (2,3,4): 
    k=(abs(y)<lim)&(qr>25)&(qr<30); print('valley circle',lim,circ(np.c_[x,y][k]))
ff=((a-ph+per/2)%per)-per/2; fvv=((a-ph)%per)-per/2
print('radial profile valley: r top bot | tooth centre')
for R in np.arange(23,36.4,.25):
    o=[round(R,2)]
    for g in(fvv,ff):
        lat=R*np.radians(g); k=(abs(r-R)<.06)&(abs(lat)<.25)
        for s,lo in((1,3),(-1,0)):
            kk=k&(N[:,2]*s>.3)&((pts[:,2]>3) if s>0 else (pts[:,2]<3)); o.append(np.round(np.median(pts[kk,2]),3) if kk.sum()>3 else None)
    print(*o)
np.savez('/tmp/fold.npz',r=r,ff=ff,fvv=fvv,ph=ph)
