import numpy as np
from m1 import P,N,F,sl
print('\n=====')
rng=np.random.default_rng(0)
def lm(f,p,it=80):
    p=np.array(p,float);l=1e-2;r=f(p);c=r@r
    for _ in range(it):
        J=np.stack([(f(p+h)-r)/h.sum() for h in np.eye(len(p))*(1e-4*(1+abs(p)))],1);A=J.T@J
        for _ in range(8):
            d=np.linalg.solve(A+l*np.diag(np.diag(A)+1e-9),-J.T@r);q=p+d;rn=f(q);cn=rn@rn
            if np.isfinite(cn) and cn<c: p,r,c=q,rn,cn;l/=4;break
            l*=4
    return p,r
per=2*np.pi/13
Q=np.concatenate([sl(z) for z in(2,2.5,3,3.5,4)]);rr=np.hypot(Q[:,0],Q[:,1]-.5)
O=Q[rr>26.5];O=O[rng.permutation(len(O))[:6000]]
def curve(p):
    xc,Rs,al,Re,be,L,Rf=p
    t=np.linspace(0,al,60);pts=[np.c_[xc-Rs*np.cos(t),Rs*np.sin(t)]]
    # heading after seat: tangent dir (sin a, cos a); concave turning toward +x
    e=pts[-1][-1];a=al
    cen=e+Re*np.array([np.cos(a),-np.sin(a)]);t=np.linspace(a,a+be,40);pts.append(np.c_[cen[0]-Re*np.cos(t),cen[1]+Re*np.sin(t)])
    e=pts[-1][-1];a=a+be;e2=e+L*np.array([np.sin(a),np.cos(a)]);pts.append(np.linspace(e,e2,20))
    cen=e2-Rf*np.array([np.cos(a),-np.sin(a)]);t=np.linspace(a,a-5.5/Rf,60);pts.append(np.c_[cen[0]+Rf*np.cos(t),cen[1]-Rf*np.sin(t)])
    return np.concatenate(pts)
def sd(c,q):
    a=c[:-1];b=c[1:];d=b-a;k=(d**2).sum(1)>1e-14;a,d=a[k],d[k];L2=(d**2).sum(1)
    out=np.empty(len(q))
    for s in range(0,len(q),1000):
        w=q[s:s+1000,None]-a[None];t=np.clip((w*d).sum(2)/L2,0,1);e=w-t[...,None]*d;D=(e**2).sum(2);i=D.argmin(1);j=np.arange(len(i))
        out[s:s+1000]=np.sqrt(D[j,i])*np.sign(d[i,0]*w[j,i,1]-d[i,1]*w[j,i,0])
    return out
def res(p):
    v=O-p[7:9];r=np.hypot(*v.T);a=np.arctan2(v[:,1],v[:,0])-p[9];f=(a+per/2)%per-per/2
    q=np.c_[r*np.cos(f),abs(r*np.sin(f))];k=r<35.0
    e=np.zeros(len(O));e[k]=np.clip(sd(curve(p[:7]),q[k]),-.4,.4);return e
p0=[33.7,5.5,.75,9,.3,1,8,0,.495,np.radians(7.65)+per/2]
p,r=lm(res,p0,40);print('tooth xc,Rs,al(deg),Re,be,L,Rf,cx,cy,valleyphase',np.round([*p[:2],np.degrees(p[2]),p[3],np.degrees(p[4]),*p[5:9],np.degrees(p[9])],3),'rms',r.std(),'p95',np.percentile(abs(r),95))
C=p[7:9];vph=p[9]
# simplest variant no straight
# bevel
rp=np.hypot(P[:,0]-C[0],P[:,1]-C[1]);a=np.arctan2(P[:,1]-C[1],P[:,0]-C[0]);ft=(a-vph)%per-per/2
k=(rp>28.5)&(rp<35.3)&(abs(ft*rp)<1.1)&(abs(N[:,2])>.4)
for nm,kk,sg in(('top',k&(P[:,2]>3),1),('bot',k&(P[:,2]<3),-1)):
    i=np.where(kk)[0];i=i[rng.permutation(len(i))[:5000]];R=rp[i];z=P[i,2]
    def f(p):
        z0,R0,s,Rb=p;th=np.arctan(s);u=np.maximum(R-R0,0)
        # arc starting with slope s
        cx=-Rb*np.sin(th);cy=-Rb*np.cos(th);d=-(cy+np.sqrt(np.maximum(Rb**2-(u-cx)**2,1e-9)))
        return z0-sg*np.where(u>0,d,0)-z
    q,e=lm(f,[5.85 if sg>0 else 0,29.8,.07,12]);print('bevel',nm,q,e.std())
# scallop
fv=(a-vph+per/2)%per-per/2;x=rp*np.cos(fv);y=rp*np.sin(fv)
k=(rp>24.5)&(rp<28.0)&(abs(y)<4)&(abs(N[:,2])>.4)
for nm,kk,sg in(('top',k&(P[:,2]>3.5),1),('bot',k&(P[:,2]<2.5),-1)):
    i=np.where(kk)[0];i=i[rng.permutation(len(i))[:8000]]
    def f(p):
        z0,x0,R,h=p;q=R**2-(x[i]-x0)**2-y[i]**2;d=np.sqrt(np.maximum(q,0))-h
        return z0-sg*np.maximum(d,0)-P[i,2]
    q,e=lm(f,[5.85 if sg>0 else 0,28.9,6,5]);print('sphere',nm,q,'rim r',np.sqrt(q[2]**2-q[3]**2),'depth',q[2]-q[3],e.std())
    def f(p):
        z0,x0,R,h,m=p;q=R**2-m*(x[i]-x0)**2-y[i]**2;d=np.sqrt(np.maximum(q,0))-h
        return z0-sg*np.maximum(d,0)-P[i,2]
    q,e=lm(f,[*q,1]);print(' ellipsoid',nm,q,'rim r',np.sqrt(q[2]**2-q[3]**2),e.std())
# spline: groove centre phase, half widths
S=Q[rr<13.2];S=S[rng.permutation(len(S))[:5000]];ps=np.radians(24)
def sres(p):
    cx,cy,ph,rt,rr_,w,sl_,f1,f2=p
    v=S-[cx,cy];r=np.hypot(*v.T);f=abs((np.arctan2(v[:,1],v[:,0])-ph+ps/2)%ps-ps/2)
    # groove polygon: root arc r=rr_, flank y=w-sl*(x-11.8), tip arc r=rt ; rounded by chaikin-like circles
    return np.clip(sd(sp(p),np.c_[r*np.cos(f),r*np.sin(f)]),-.4,.4)
def fil(A,B,Cc,R,n=14):
    u=(A-B)/np.linalg.norm(A-B);v=(Cc-B)/np.linalg.norm(Cc-B);h=np.arccos(np.clip(u@v,-1,1))/2;m=u+v;m/=np.linalg.norm(m)
    c=B+m*R/np.sin(h);t1=B+u*R/np.tan(h);t2=B+v*R/np.tan(h);a1=np.arctan2(*(t1-c)[::-1]);a2=np.arctan2(*(t2-c)[::-1]);d=(a2-a1+np.pi)%(2*np.pi)-np.pi
    t=a1+d*np.linspace(0,1,n);return c+R*np.c_[np.cos(t),np.sin(t)]
def sp(p):
    _,_,_,rt,ro,w,s,f1,f2=p
    def hit(R):
        x=R
        for _ in range(20): x=np.sqrt(R*R-(w-s*(x-11.8))**2)
        return np.array([x,w-s*(x-11.8)])
    A=hit(ro);B=hit(rt);h=ps/2;E=rt*np.array([np.cos(h),np.sin(h)]);am=lambda R,q,t:R*np.array([np.cos(np.arctan2(q[1],q[0])+t),np.sin(np.arctan2(q[1],q[0])+t)])
    c1=fil(am(ro,A,-.02),A,B,max(f1,.01));c2=fil(A,B,am(rt,B,.02),max(f2,.01))
    t0=np.arctan2(c1[0,1],c1[0,0]);t1=np.arctan2(c2[-1,1],c2[-1,0])
    r0=np.linspace(0,t0,12);r1=np.linspace(t1,h,12)
    return np.concatenate([ro*np.c_[np.cos(r0),np.sin(r0)],c1,c2,rt*np.c_[np.cos(r1),np.sin(r1)]])
q,e=lm(sres,[0,.495,np.radians(1.97),11.025,12.53,1.172,.622,.15,.4]);print('spline cx cy phase rtip rroot halfw@11.8 slope filRoot filTip',np.round(q,4),np.degrees(q[2]),e.std(),np.percentile(abs(e),95))
H=np.array([[20.793,-4.064],[17.932,11.77],[4.75,21.107],[-11.216,18.225],[-20.1,5.01],[-17.468,-10.762],[-4.427,-20.161],[11.556,-17.3]])
def hf(p): t=p[3]+np.arange(8)*np.pi/4;return (H-np.c_[p[0]+p[2]*np.cos(t),p[1]+p[2]*np.sin(t)]).ravel()
q,e=lm(hf,[.28,.47,21,np.radians(-12.5)]);print('holes',q,np.degrees(q[3]),e.reshape(-1,2).round(3).tolist())
