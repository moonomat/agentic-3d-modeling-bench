import numpy as np
from PIL import Image
d=np.load('/tmp/scan.npz');P,N,F=d['P'],d['N'],d['F']
C=P[F].mean(1)
fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-20
pts=np.concatenate([P,C]);ns=np.concatenate([N,fn])
def view(right,up,name,s=20,box=None,scale=None):
    r=np.array(right,float);r/=np.linalg.norm(r);u=np.array(up,float);u-=r*(u@r);u/=np.linalg.norm(u);f=np.cross(r,u)
    x,y,z=pts@r,pts@u,pts@f
    if box is None: box=(x.min()-1,x.max()+1,y.min()-1,y.max()+1)
    k=(x>box[0])&(x<box[1])&(y>box[2])&(y<box[3])
    x,y,z=x[k],y[k],z[k];n=ns[k]
    W=int((box[1]-box[0])*s)+1;H=int((box[3]-box[2])*s)+1
    ix=((x-box[0])*s).astype(int);iy=H-1-((y-box[2])*s).astype(int)
    o=np.argsort(z)
    L=r*-.5+u*.6+f*.65;L/=np.linalg.norm(L)
    im=np.full((H,W,3),255,np.uint8)
    sh=np.clip(n@L,0,1)*.8+.15
    c=(np.stack([sh,sh,sh],1)*255).astype(np.uint8)
    back=(n@f)<-0.1; c[back]=c[back]//2+np.array([90,0,0],np.uint8)
    im[iy[o],ix[o]]=c[o]
    dep=np.full((H,W),np.nan);dep[iy[o],ix[o]]=z[o]
    Image.fromarray(im).save(name);return dep,box
if __name__=='__main__':
    view((1,0,0),(0,1,0),'/tmp/v_front.png',14)
    view((-1,0,0),(0,1,0),'/tmp/v_back.png',14)
    view((1,0,0),(0,0,-1),'/tmp/v_y.png',14)
    view((1,.3,0),(-.3,.6,.8),'/tmp/v_iso.png',14)
