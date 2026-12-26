import numpy as np
d=np.load('/tmp/scan.npz');P,N,F=d['P'],d['N'],d['F']
def sl(z0):
    s=P[:,2][F]-z0; k=(s.min(1)<0)&(s.max(1)>0); T=P[F[k]]; s=s[k]; out=[]
    for a,b in((0,1),(1,2),(2,0)):
        m=(s[:,a]*s[:,b])<0; t=s[m,a]/(s[m,a]-s[m,b]); out.append(T[m,a]+t[:,None]*(T[m,b]-T[m,a]))
    return np.concatenate(out)[:,:2]
def circ(q):
    A=np.c_[2*q,np.ones(len(q))];s=np.linalg.lstsq(A,(q**2).sum(1),rcond=None)[0];r=np.sqrt(s[2]+s[0]**2+s[1]**2);e=np.hypot(*(q-s[:2]).T)-r;return s[0],s[1],r,e.std()
