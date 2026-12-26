import numpy as np
from PIL import Image,ImageDraw
exec(open('tmp/m2.py').read().split("s=sl(2.9)")[0])
def pol(X,c):return np.hypot(*(X-c).T),np.degrees(np.arctan2(*(X-c).T[::-1]))%360
tc=np.array([.04,.52]);sc=np.array([-.11,.55])
# spheres
for side,z0 in((1,5.83),(-1,0)):
  r,a=pol(C[:,:2],sc);S=[]
  for g in range(13):
    ga=21.64+g*360/13;d=abs((a-ga+180)%360-180)
    dep=(z0-C[:,2])*side
    m=(d<6)&(r<27.9)&(r>25)&(dep>.12)&(dep<.95)&(abs(n[:,2])<.93)
    X=C[m]
    for _ in range(5):
      c=np.linalg.lstsq(np.c_[2*X,np.ones(len(X))],(X**2).sum(1),rcond=None)[0];R=np.sqrt(c[3]+(c[:3]**2).sum());e=np.linalg.norm(X-c[:3],axis=1)-R;X=X[abs(e)<max(.02,2*e.std())]
    p=pol(c[None,:2],sc);S.append((R,p[0][0],(p[1][0]-ga+180)%360-180,c[2],e.std(),len(X)))
  print('sphere side',side);print(np.round(np.array(S),3)); print('med',np.round(np.median(S,axis=0),3))
# bevel & hub profile: median z of up/down faces by r
hc=np.array([-.004,.4975])
def prof(ctr,up,rs,ang=None,w=.05,lo=0,hi=9):
  r,a=pol(C[:,:2],ctr);o=[]
  for q in rs:
    m=(abs(r-q)<w)&(n[:,2]*up>.2)&(C[:,2]>lo)&(C[:,2]<hi)
    if ang is not None:m&=ang(a)
    o.append((round(q,2),round(float(np.median(C[m,2])),3) if m.sum()>5 else None,round(float(C[m,2].std()),3) if m.sum()>5 else None))
  return o
tooth=lambda a:abs((a-7.68+180/13)%(360/13)-180/13)<3.0
for up in(1,-1):print('bevel',up,*prof(tc,up,np.arange(27,36.2,.4),tooth),sep='\n ')
# centre of bevel: circle fit at slices
for z in(.3,.8,5.0,5.5):
  q=sl(z).mean(1)[:,:2];r,a=pol(q,tc);m=(r>30)&(abs((a-7.68+180/13)%(360/13)-180/13)<2.5);c,k=rc(q[m],.1);print('bevel circle',z,np.round(c,3))
# hub fillet + top edge + bore chamfers
r,a=pol(C[:,:2],hc)
m=(abs(r-17)<.05)|1>0
for z in list(np.arange(5.85,7.2,.1))+list(np.arange(8.3,8.8,.05)):
  k=(abs(C[:,2]-z)<.02)&(r>15.5)&(r<20)&(n[:,2]<.98);print('hub z%.2f r %.3f'%(z,np.median(r[k]) if k.sum() else -1),end='; ')
print()
for z in list(np.arange(0,1.2,.1))+list(np.arange(7.7,8.8,.1)):
  k=(abs(C[:,2]-z)<.02)&(r<14);print('bore z%.2f rmin %.3f rmax %.3f'%(z,np.percentile(r[k],1),np.percentile(r[k],99)),end='; ')
print()
# spline
q=sl(3.5).mean(1)[:,:2];q=q[pol(q,hc)[0]<14];sp=hc
for _ in range(3):
  r,a=pol(q,sp);sp=np.array(circ(q[r>12.25])[:2])
r,a=pol(q,sp);print('spline c',sp,'maj',circ(q[r>12.25]),'min',circ(q[r<11.15]))
f=[abs(np.mean((r-r.mean())*np.exp(1j*k*np.radians(a)))) for k in range(5,30)];N=5+int(np.argmax(f));print('N',N)
ph=np.degrees(np.angle(np.mean((r-r.mean())*np.exp(1j*N*np.radians(a)))))/N;print('groove phase',ph)
p=360/N;x=(a-ph+p/2)%p-p/2
for u in np.arange(0,p/2+.01,.4):
  k1=abs(x-u)<.2;k2=abs(x+u)<.2;print('%.1f: %.3f %.3f'%(u,np.median(r[k1]),np.median(r[k2])),end=' | ')
print()
# tooth profile folded, tooth-local coords (along=y, width=x), z=2.9
q=sl(2.9).mean(1)[:,:2];r,a=pol(q,tc);m=r>26;r=r[m];a=a[m];p=360/13;x=(a-7.68+p/2)%p-p/2
for R in np.arange(28.2,36,.4):
  k=abs(r-R)<.08;xx=x[k]*np.pi/180*R;print('R%.1f  +%.3f -%.3f sd %.3f'%(R,np.median(xx[xx>0]),-np.median(xx[xx<0]),abs(xx).std()))
