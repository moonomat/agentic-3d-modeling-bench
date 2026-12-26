import numpy as np
from PIL import Image
exec(open('tmp/m2.py').read().split("s=sl(2.9)")[0])
def pol(X,c):return np.hypot(*(X-c).T),np.degrees(np.arctan2(*(X-c).T[::-1]))%360
tc=np.array([.04,.52])
# bevel arc: tooth-face samples, drop below face
r,a=pol(C[:,:2],tc);tooth=abs((a-7.68+180/13)%(360/13)-180/13)<2.3
def nm(fun,x0,step,it=600):
  x0=np.array(x0,float);S=[x0]+[x0+np.eye(len(x0))[i]*step[i] for i in range(len(x0))];f=[fun(s) for s in S]
  for _ in range(it):
    o=np.argsort(f);S=[S[i] for i in o];f=[f[i] for i in o];c=np.mean(S[:-1],0);x=2*c-S[-1];fx=fun(x)
    if fx<f[0]:
      y=3*c-2*S[-1];fy=fun(y);S[-1],f[-1]=(y,fy) if fy<fx else (x,fx)
    elif fx<f[-2]:S[-1],f[-1]=x,fx
    else:
      y=.5*(c+S[-1]);fy=fun(y)
      if fy<f[-1]:S[-1],f[-1]=y,fy
      else:
        S=[S[0]]+[.5*(s+S[0]) for s in S[1:]];f=[fun(s) for s in S]
  return S[0],f[0]
for up in(1,-1):
  xs=np.arange(29.8,35.41,.2);zs=[]
  for q in xs:
    m=tooth&(abs(r-q)<.04)&(n[:,2]*up>.3);zs.append(np.median(C[m,2]))
  zs=np.array(zs)
  def f(p):
    z0,r0,R=p;d=np.clip(xs-r0,0,R*.999);return np.mean(abs(z0-up*(R-np.sqrt(R*R-d*d))-zs))
  print('bevel',up,nm(f,[5.85 if up>0 else 0,29.3,14],[.05,.3,2]))
# flank fit
q=sl(2.9).mean(1)[:,:2];r2,a2=pol(q,tc);p=360/13;x=np.radians((a2-7.68+p/2)%p-p/2);m=(r2>27.5)&(r2<35.3);X=np.c_[abs(r2*np.sin(x)),r2*np.cos(x)][m]
def f(p):
  gr,sr,phi,Rf=p;h=np.pi/13;c=np.array([gr*np.sin(h),gr*np.cos(h)]);u=np.array([-np.cos(phi),-np.sin(phi)]) # from seat centre to tangent pt
  fc=c+u*(sr+Rf);d1=np.hypot(*(X-c).T)-sr;d2=Rf-np.hypot(*(X-fc).T)
  v=X-c;ang=np.arctan2(-v[:,1],-v[:,0]);return np.mean(abs(np.where(ang>phi,d1,d2)))
for g0 in((33.775,5.61,.4,20),(33.775,5.6,.2,60)):print('flank gr sr phi Rf',nm(f,g0,[.05,.05,.1,10]))
# holes
H=np.array([[20.792,-4.065],[17.932,11.768],[4.75,21.104],[-11.215,18.224],[-20.101,5.008],[-17.468,-10.762],[-4.426,-20.161],[11.557,-17.3]])
c=circ(H);print('hole ring',np.round(c,3));R,A2=pol(H,np.array(c[:2]));print(np.round(R,3),np.round((A2-np.arange(8)*45+12.4+180)%360-180,3))
# face height maps, local detail +-0.15mm
for up,z0,nmf in((1,5.85,'top'),(-1,0,'bot')):
  m=(n[:,2]*up>.8);u=((C[m,0]+37)/74*1000).astype(int);v=((37-C[m,1])/74*1000).astype(int);zz=C[m,2]
  zz=np.where(zz>8,zz-2.97,zz) if up>0 else zz
  g=np.full((1000,1000),np.nan);g[v,u]=zz;Image.fromarray(np.nan_to_num(np.clip((g-z0)*up*600+128,1,255)).astype('u1')).save(f'tmp/h_{nmf}.png')
