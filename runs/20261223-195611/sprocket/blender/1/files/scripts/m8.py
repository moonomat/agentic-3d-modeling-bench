import numpy as np
from lib import P,n
src=open('m6.py').read();exec(src[src.index('def gn'):src.index('q=P[:,:2]-ct')].replace("P[:,2]","P[:,2]"))
z=P[:,2]+.004;r=np.hypot(P[:,0],P[:,1]);rng=np.random.default_rng(0)
for s in(1,-1):
    k=np.nonzero((n[:,2]*s>.6)&(n[:,2]*s<.985)&(r>30)&(r<35.6))[0];k=rng.choice(k,8000)
    f=lambda p:np.hypot(r[k]-p[0],(z[k]-5.84 if s>0 else -z[k])+p[1])-p[1]
    p,e=gn(f,[28.9,16]);print(s,p.round(3),np.median(e).round(4),np.median(abs(e)).round(4))
