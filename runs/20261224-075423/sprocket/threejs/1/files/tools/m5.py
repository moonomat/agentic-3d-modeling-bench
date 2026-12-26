import numpy as np
from PIL import Image
from m1 import P,N,F,sl
print('\n=====')
C=np.array([-.002,.495]);PH=7.65;per=360/13
p=P-[C[0],C[1],0]; r=np.hypot(p[:,0],p[:,1]);a=np.degrees(np.arctan2(p[:,1],p[:,0]))
f=np.radians(((a-PH)%per)-per/2) # valley at 0
x=r*np.cos(f);y=r*np.sin(f)
g=.1
def hm(k,x,y,x0,x1,y0,y1):
    nx=int(round((x1-x0)/g));ny=int(round((y1-y0)/g));m=np.full((ny,nx),np.nan)
    ix=((x-x0)/g).astype(int);iy=((y-y0)/g).astype(int);k=k&(x>=x0)&(x<x1)&(y>=y0)&(y<y1);id=iy[k]*nx+ix[k];z=p[k,2];o=np.argsort(id);id=id[o];z=z[o]
    u,s=np.unique(id,return_index=True)
    for i,q in zip(u,np.split(z,s[1:])): m[i//nx,i%nx]=np.median(q)
    return m
T=hm((N[:,2]>.35)&(p[:,2]>3),x,y,24,37,-8,8);B=hm((N[:,2]<-.35)&(p[:,2]<3),x,y,24,37,-8,8)
np.save('/tmp/T.npy',T);np.save('/tmp/B.npy',B)
S=(T+(5.85-B))/2
np.set_printoptions(linewidth=250,precision=2,suppress=True)
print('avg depth map rows y, cols x from 25.2 step .3')
print('      ',np.arange(25.25,31,.3))
Y=np.arange(-8,8,g)+g/2
S2=(S+S[::-1])/2
for yy in np.arange(.05,8,.3): i=int((yy+8)/g); print(round(yy,2),5.85-S2[i][np.arange(12,70,3)])
# tooth bevel
ft=np.radians(((a-PH+per/2)%per)-per/2); xt=r*np.cos(ft);yt=r*np.sin(ft)
T2=hm((N[:,2]>.35)&(p[:,2]>3),xt,yt,28,37,-5,5);B2=hm((N[:,2]<-.35)&(p[:,2]<3),xt,yt,28,37,-5,5);S=(T2+5.85-B2)/2;S=(S+S[::-1])/2
print('tooth top: cols x from 29.05 step .5');
for yy in np.arange(.05,4,.3): i=int((yy+5)/g); print(round(yy,2),5.85-S[i][np.arange(10,80,5)])
# flank halfwidth vs z, at R=30,32,34
for R in (30,32,34):
    print('R',R)
    for z in np.arange(.1,5.9,.2 if R<33 else .3):
        k=(abs(r-R)<.1)&(abs(p[:,2]-z)<.05)&(abs(N[:,2])<.9)
        if k.sum()>9: print(round(z,2),round(np.median(abs(yt[k])),3),end=' ; ')
    print()
print('valley x vs z')
for z in np.arange(.8,5.2,.15):
    k=(abs(y)<.4)&(abs(p[:,2]-z)<.05)&(r>25); print(round(z,2),round(np.median(x[k]),3),end=' ; ')
print('\ntip: r vs lateral pct, and vs z')
k0=r>35.2
for yy in np.arange(-1.6,1.7,.2):
    k=k0&(abs(yt-yy)<.05)&(abs(N[:,2])<.6)&(p[:,2]>1.5)&(p[:,2]<4.3); print(round(yy,2),np.round(np.percentile(xt[k],[10,50,90]),2),end=' ; ')
print()
for z in np.arange(.8,5.2,.2):
    k=k0&(abs(yt)<.5)&(abs(p[:,2]-z)<.05); print(round(z,2),np.round(np.percentile(xt[k],[50,95]),2),end=' ; ')
