import numpy as np
import sys;W=sys.argv[1]
from lib import P,n,A,phase
z=P[:,2];ct=np.array([.045,.006]);tp=None
def gn(f,p,it=40):
    p=np.array(p,float);lam=1e-3;e=f(p);c=np.median(abs(e))
    for _ in range(it):
        w=np.minimum(1,.03/np.maximum(abs(e),1e-9))**.5
        J=np.c_[tuple((f(p+h)-e)/1e-5 for h in np.eye(len(p))*1e-5)]
        JJ=(J*w[:,None]).T@(J*w[:,None]);g=(J*w[:,None]).T@(e*w)
        d=np.linalg.solve(JJ+lam*np.diag(np.diag(JJ)+1e-9),-g);e2=f(p+d);
        H=lambda e:np.where(abs(e)<.03,e*e/2,.03*(abs(e)-.015)).sum()
        if H(e2)<H(e):p=p+d;e=e2;lam/=3
        else:lam*=5
    return p,e
q=P[:,:2]-ct;r=np.hypot(*q.T);th=np.degrees(np.arctan2(q[:,1],q[:,0]))
tp=phase((abs(n[:,2])<.12)&(z>2)&(z<4)&(r>27),ct,13)
i=np.round((th-tp-180/13)/(360/13));a=np.radians(th-tp-180/13-i*360/13);i=i.astype(int)%13
X=r*np.cos(a);Y=r*np.sin(a)   # valley frame
rng=np.random.default_rng(0)
print('@@ tooth phase',tp)
for s,nm in((1,'top'),(-1,'bot')):
    if W!=nm:continue
    m=(n[:,2]*s>.4)&(n[:,2]*s<.95)&(r>25.4)&((z<5.7)if s>0 else(z>.13))&(np.hypot(X-33.17,Y)<7.4)&(np.hypot(X-33.17,Y)>5.2)&(abs(Y)<3.2)
    idx=np.nonzero(m)[0]
    def sph(k):return lambda p:np.sqrt((X[k]-p[0])**2+(Y[k]-p[3])**2+(z[k]-p[1])**2)-p[2]
    k=rng.choice(idx,8000);p,e=gn(sph(k),[30,5.8+6 if s>0 else -6,8,0]);print(nm,'sphere xc,zc,R,yc',p.round(3),'med|e|',np.median(abs(e)).round(4))
    # torus alternative: circle in radial plane revolved about vertical axis at xc
    def tor(p):return np.sqrt((np.hypot(X[k]-p[0],Y[k])-p[3])**2+(z[k]-p[1])**2)-p[2]
    p2,e2=gn(tor,[31,p[1],p[2],1.]);print('   torus',p2.round(3),np.median(abs(e2)).round(4))
    for v in range(13):
        kk=idx[i[idx]==v];kk=rng.choice(kk,1500)
        f=lambda q:np.sqrt((X[kk]-q[0])**2+(Y[kk]-q[1])**2+(z[kk]-q[2])**2)-p[2]
        qq,e=gn(f,[p[0],0,p[1]]);print('   v',v,qq.round(2),np.median(abs(e)).round(3))
    m=(n[:,2]*s>.6)&(n[:,2]*s<.99)&(abs(a)>np.radians(9))&(r>30.6)&(r<35.5);k=rng.choice(np.nonzero(m)[0],8000)
    p,e=gn(lambda p:np.hypot(r[k]-p[0],z[k]-p[1])-p[2],[29.3,5.8-14 if s>0 else 14,14]);print(nm,'tooth bevel arc r0,z0,R',p.round(3),np.median(abs(e)).round(4))
# tooth outline : seat arc R1 centre(x1,0) to angle a1; arc R2 tangent to a2; optional line L; convex arc R3
hz=abs(n[:,2])<.12;k=np.nonzero(hz&(z>1.6)&(z<4.2)&(r>27.5)&(r<35.65))[0];k=rng.choice(k,8000)
def prof(p,x,y):
    x1,R1,a1,R2,a2,L,R3=p;y=abs(y)
    c1=np.array([x1,0]);u=lambda t:np.array([-np.cos(t),np.sin(t)])
    c2=c1+(R1-R2)*u(a1);e2=c2+R2*u(a2);t=np.array([np.sin(a2),np.cos(a2)]);e3=e2+L*t;c3=e3+R3*u(a2)
    d=np.c_[x,y];A1=np.arctan2(y,x1-x);
    s1=R1-np.hypot(*(d-c1).T);v=d-c2;s2=R2-np.hypot(*v.T);l=(d-e2)@t;s3=-(d-e2)@(-u(a2))*1.0
    s3=-(d-e2)@u(a2);s4=np.hypot(*(d-c3).T)-R3
    A2=np.arctan2(v[:,1],-v[:,0])
    return np.where(l>L,s4,np.where(l>0,s3,np.where((A1<a1),s1,s2)))
best=None
for R1,R2 in() if W!='tooth' else ((6,5),(5.3,8),(5.5,5)):
    p,e=gn(lambda p:prof(p,X[k],Y[k]),[28.18+R1,R1,.6,R2,1.15,.8,10],60);c=np.median(abs(e));print('tooth x1,R1,a1,R2,a2,L,R3',p.round(4),c.round(4),np.percentile(abs(e),95).round(3))
if W!='misc':sys.exit()
# spline
cs=np.array([-.015,-.011]);q=P[:,:2]-cs;rs=np.hypot(*q.T);ts=np.degrees(np.arctan2(q[:,1],q[:,0]));sp=phase(hz&(z>1.5)&(z<7.3)&(rs<14),cs,15)
b=np.radians(abs((ts-sp+12)%24-12));k=np.nonzero(hz&(z>1.5)&(z<7.3)&(rs>11.6)&(rs<12.35))[0]
sx=rs[k]*np.cos(b[k]);sy=rs[k]*np.sin(b[k]);M=np.polyfit(sx,sy,1);print('@@ spline phase',sp,'flank y=m x+c',M,'halfangle',np.degrees(np.arctan(-M[0])),'std',(sy-np.polyval(M,sx)).std())
# hole chamfer
H=[(-17.463,-11.260),(-4.426,-20.658),(11.562,-17.798),(20.79,-4.56),(17.936,11.27),(4.754,20.604),(-11.21,17.722),(-20.1,4.51)]
for ro in np.arange(2.5,3.7,.1):
    o=[]
    for s in(1,-1):
        zz=[]
        for h in H:
            d=np.hypot(P[:,0]-h[0],P[:,1]-h[1]);kk=(abs(d-ro)<.03)&(n[:,2]*s>.3);zz.append(np.median(z[kk]))
        o.append(np.round(zz,2))
    print('%.1f'%ro,o[0],o[1])
