import numpy as np
def lm(f,p,it=80):
    p=np.array(p,float);l=1e-2;r=f(p);c=r@r
    for _ in range(it):
        J=np.stack([(f(p+h)-r)/h.sum() for h in np.eye(len(p))*(1e-4*(1+abs(p)))],1);A=J.T@J
        for _ in range(8):
            d=np.linalg.solve(A+l*np.diag(np.diag(A)+1e-9),-J.T@r);q=p+d;rn=f(q);cn=rn@rn
            if np.isfinite(cn) and cn<c: p,r,c=q,rn,cn;l/=4;break
            l*=4
    return p,r
H=np.array([[20.793,-4.064],[17.932,11.77],[4.75,21.107],[-11.216,18.225],[-20.1,5.01],[-17.468,-10.762],[-4.427,-20.161],[11.556,-17.3]])
def hf(p): t=p[3]+np.arange(8)*np.pi/4;return (H-np.c_[p[0]+p[2]*np.cos(t),p[1]+p[2]*np.sin(t)]).ravel()
q,e=lm(hf,[.28,.47,21,np.radians(-12.5)]);print('holes',q,np.degrees(q[3]),e.reshape(-1,2).round(3).tolist())
