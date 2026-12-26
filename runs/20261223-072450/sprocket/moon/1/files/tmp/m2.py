import numpy as np
from PIL import Image,ImageDraw
exec(open('tmp/m1.py').read().split("def plane")[0].split("r=np.hypot")[0])
def sl(z):
  a=P[:,:,2]-z;S=[]
  for i,j in((0,1),(1,2),(2,0)):
    k=(a[:,i]*a[:,j])<0;t=a[k,i]/(a[k,i]-a[k,j]);S.append((np.nonzero(k)[0],P[k,i]+(P[k,j]-P[k,i])*t[:,None]))
  idx=np.concatenate([s[0] for s in S]);q=np.concatenate([s[1] for s in S]);o=np.argsort(idx,kind='stable');return q[o].reshape(-1,2,3)
def circ(X):
  c=np.linalg.lstsq(np.c_[2*X[:,:2],np.ones(len(X))],(X[:,:2]**2).sum(1),rcond=None)[0];R=np.sqrt(c[2]+c[0]**2+c[1]**2)
  return c[0],c[1],R,(np.hypot(X[:,0]-c[0],X[:,1]-c[1])-R).std()
def rc(X,tol=.03,it=8):
  k=np.ones(len(X),bool)
  for _ in range(it):
    c=circ(X[k]);e=abs(np.hypot(X[:,0]-c[0],X[:,1]-c[1])-c[2]);k=e<max(tol,1.5*c[3])
  return c,k.sum()
s=sl(2.9).mean(1)[:,:2]
def pol(X,c):return np.hypot(*(X-c).T),np.degrees(np.arctan2(*(X-c).T[::-1]))%360
# roots of teeth: circle fit for the 13 gaps
c0=np.array([0,.5]);r,a=pol(s,c0)
m=r>25;ph=np.angle(np.sum((r[m]-r[m].mean())*np.exp(1j*13*np.radians(a[m]))))/13
print('tooth phase deg',np.degrees(ph))
G=[]
for k in range(13):
  g=np.degrees(ph)+(k+.5)*360/13
  da=(a-g+180)%360-180;mm=(abs(da)<7)&(r>26)&(r<31.5)
  c,n=rc(s[mm]);G.append(c);pr=pol(np.array([c[:2]]),c0)
  print('root',k,np.round(c,3),n,'polar',np.round([pr[0][0],pr[1][0]],3))
G=np.array(G);tc=circ(G);print('roller centre circle',np.round(tc,3))
tc=np.array(tc[:2]);r,a=pol(G[:,:2],tc);print('ang resid',np.round((np.unwrap(a,period=360)-np.arange(13)*360/13),2))
tr=s[pol(s,tc)[0]>35.2];print('tip circle',np.round(rc(tr,.05)[0],3))
# scallops
for z in(.3,.6,.9,1.2,4.6,4.9,5.2,5.5,5.7):
  q=sl(z).mean(1)[:,:2];r,a=pol(q,tc);R=[];ref=G
  for g in range(13):
    d=np.hypot(*(q-G[g,:2]).T);rr=pol(G[g:g+1,:2],tc)[0][0]
    mm=(d>G[g,2]+.12)&(r<rr-1.0+.6)&(r>24.7)&(abs((a-pol(G[g:g+1,:2],tc)[1][0]+180)%360-180)<8.5)
    if mm.sum()<30:continue
    c,n=rc(q[mm]);p=pol(np.array([c[:2]]),tc);R.append((g,c[2],p[0][0],(p[1][0]-pol(G[g:g+1,:2],tc)[1][0]+180)%360-180,c[0],c[1]))
  R=np.array(R)
  print('z',z,'R',np.round(np.median(R[:,1]),3),'pol r',np.round(R[:,2],2),'\n   dang',np.round(R[:,3],2),'circ',np.round(circ(R[:,4:6]),3))
# spline
for z in(2.9,8.0):
  q=sl(z).mean(1)[:,:2];r,a=pol(q,c0);m=r<14;q=q[m]
  for _ in range(3):
    r,a=pol(q,c0) if _==0 else pol(q,sc)
    top=r>12.2;sc=np.array(circ(q[top])[:2]);print('spline',z,'major',np.round(circ(q[top]),3),'minor',np.round(circ(q[r<11.3]),3) if (r<11.3).sum()>20 else r.min())
  f=[abs(np.mean((r-r.mean())*np.exp(1j*k*np.radians(a)))) for k in range(5,30)];print('count',5+int(np.argmax(f)))
