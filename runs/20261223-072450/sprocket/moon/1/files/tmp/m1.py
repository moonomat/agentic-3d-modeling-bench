import numpy as np
from PIL import Image,ImageDraw
d=np.load('tmp/scan.npz');V=d['V'].astype(float)*1e3;F=d['F'];N=d['N']
P=V[F];cn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(cn,axis=1)/2;n=cn/(2*A[:,None]+1e-20);C=P.mean(1)
r=np.hypot(C[:,0],C[:,1])
for s,nm in((1,'up'),(-1,'down')):
  m=n[:,2]*s>.97;h,e=np.histogram(C[m,2],bins=np.arange(-.15,9,.05),weights=A[m])
  print(nm,[(round(e[i],2),round(h[i],1)) for i in np.argsort(-h)[:14]])
def plane(m):
  X=C[m];w=A[m]
  for _ in range(4):
    c=np.linalg.lstsq(np.c_[X[:,:2],np.ones(len(X))]*np.sqrt(w)[:,None],X[:,2]*np.sqrt(w),rcond=None)[0]
    res=X[:,2]-X[:,:2]@c[:2]-c[2];k=abs(res)<max(3*np.std(res)*.8,.02);X=X[k];w=w[k]
  print('plane',c,'rms',res.std(),len(X));return c
plane((n[:,2]<-.99)&(r<27)&(r>15)); 
for lo,hi in((5,6.5),(8,9)): plane((n[:,2]>.99)&(C[:,2]>lo)&(C[:,2]<hi)&(r<27))
def circ(X,w=None):
  c=np.linalg.lstsq(np.c_[2*X[:,:2],np.ones(len(X))],(X[:,:2]**2).sum(1),rcond=None)[0];R=np.sqrt(c[2]+c[0]**2+c[1]**2)
  e=np.hypot(X[:,0]-c[0],X[:,1]-c[1])-R;return c[0],c[1],R,e.std()
m=(abs(n[:,2])<.1)&(C[:,2]>6.8)&(C[:,2]<8)&(r>14.5);print('hub circle',circ(C[m]),m.sum())
hc=circ(C[m])[:2]
# slices
def sl(z):
  a=P[:,:,2]-z;S=[]
  for i,j in((0,1),(1,2),(2,0)):
    k=(a[:,i]*a[:,j])<0;t=a[k,i]/(a[k,i]-a[k,j]);S.append((np.nonzero(k)[0],P[k,i]+(P[k,j]-P[k,i])*t[:,None]))
  idx=np.concatenate([s[0] for s in S]);q=np.concatenate([s[1] for s in S]);o=np.argsort(idx,kind='stable');return q[o].reshape(-1,2,3)
out={}
for z in(.3,1,2,2.9,4,5,5.5,6.2,7,8,8.6):out[str(z)]=sl(z)
np.savez('tmp/slices.npz',**out)
s=out['2.9'].mean(1)[:,:2];
# holes: angular clusters r 17..24
rr=np.hypot(*(s-hc).T);aa=np.degrees(np.arctan2(s[:,1]-hc[1],s[:,0]-hc[0]))%360
m=(rr>16.5)&(rr<24);X=s[m];lab=-np.ones(len(X));c=0
while (lab<0).any():
  seed=X[lab<0][0];k=(np.hypot(*(X-seed).T)<5)&(lab<0);lab[k]=c;q=circ(X[k]);print('hole',np.round(q,3),'n',k.sum(),'polar r %.3f a %.2f'%(np.hypot(q[0]-hc[0],q[1]-hc[1]),np.degrees(np.arctan2(q[1]-hc[1],q[0]-hc[0]))%360));c+=1
im=Image.new('RGB',(1600,1600),'white');D=ImageDraw.Draw(im);S=21.5
for z,col in(('0.3','green'),('2.9','black'),('5.5','blue'),('8','red')):
  for a,b in out[z]:D.line([800+a[0]*S,800-a[1]*S,800+b[0]*S,800-b[1]*S],fill=col)
im.save('tmp/slices.png')
# radial profile r-z
h=np.histogram2d(np.hypot(C[:,0]-hc[0],C[:,1]-hc[1]),C[:,2],bins=[np.arange(10,38,.02),np.arange(-.3,9.2,.02)],weights=A)[0]
g=255-np.clip(h*1200,0,255);g=np.flipud(g.T).astype('u1');Image.fromarray(g).save('tmp/rz.png')
