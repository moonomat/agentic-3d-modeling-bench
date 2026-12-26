import numpy as np
class S: pass
def least_squares(f,x0,loss=None,f_scale=3,max_nfev=300):
    x=np.array(x0,float);l=1e-2
    cost=lambda r:(2*f_scale**2*(np.sqrt(1+(r/f_scale)**2)-1)).sum()/2
    r=f(x);c=cost(r)
    for _ in range(max_nfev):
        J=np.empty((len(r),len(x)))
        for i in range(len(x)):
            h=1e-6*max(1,abs(x[i]));y=x.copy();y[i]+=h;J[:,i]=(f(y)-r)/h
        w=1/np.sqrt(1+(r/f_scale)**2);A=J.T@(w[:,None]*J);g=J.T@(w*r);ok=False
        for _ in range(12):
            d=np.linalg.solve(A+l*np.diag(np.diag(A)+1e-9),-g);r2=f(x+d);c2=cost(r2)
            if c2<c: ok=True;break
            l*=4
        if not ok:break
        done=c-c2<1e-9*c;x=x+d;r=r2;c=c2;l=max(l/5,1e-9)
        if done:break
    s=S();s.x=x;s.cost=c;return s
