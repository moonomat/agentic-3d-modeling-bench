import numpy as np
src=open('m6.py').read();a_=src.index('def gn');b_=src.index("rng=np.random")
from lib import P,n,A,phase
z=P[:,2];ct=np.array([.045,.006]);exec(src[a_:src.index('q=P[:,:2]-ct')])
rng=np.random.default_rng(0);r0=np.hypot(P[:,0],P[:,1]);tp=7.6211
S={'top':[[28.97,.06,10.29],[29.05,.08,10.26],[29.1,.07,10.21],[29.14,-.03,10.16],[29.13,-.1,10.22],[29.13,-.16,10.26],[29.07,-.2,10.31],[29.02,-.21,10.33],[28.97,-.18,10.32],[28.9,-.16,10.28],[28.88,-.13,10.29],[28.87,-.04,10.3],[28.9,.03,10.3]],
'bot':[[28.9,.23,-4.53],[28.98,.27,-4.53],[29.05,.26,-4.56],[29.14,.28,-4.58],[29.16,.23,-4.54],[29.19,.16,-4.52],[29.19,.07,-4.51],[29.16,-.01,-4.52],[29.09,-.05,-4.53],[29.,-.05,-4.57],[28.92,.02,-4.56],[28.88,.09,-4.53],[28.88,.15,-4.52]]}
def pattern(X,N,a0):
    j=np.arange(N)
    def f(p):
        t=np.radians(p[3]+j*360/N);return np.r_[p[0]+p[2]*np.cos(t)-X[:,0],p[1]+p[2]*np.sin(t)-X[:,1]]
    p,e=gn(f,[0,0,np.hypot(*X.T).mean(),a0]);return p.round(4),abs(e).max().round(3)
for k,s in S.items():
    s=np.array(s);t=np.radians(tp+180/13+np.arange(13)*360/13)
    W=np.c_[s[:,0]*np.cos(t)-s[:,1]*np.sin(t),s[:,0]*np.sin(t)+s[:,1]*np.cos(t)]+ct
    print(k,'scallop ring cx,cy,R,phase',pattern(W,13,tp+180/13))
H=np.array([(-17.463,-11.260),(-4.426,-20.658),(11.562,-17.798),(20.79,-4.56),(17.936,11.27),(4.754,20.604),(-11.21,17.722),(-20.1,4.51)])
print('holes',pattern(H,8,-147))
th=np.degrees(np.arctan2(P[:,1]-ct[1],P[:,0]-ct[0]));a=(th-tp+180/13)%(360/13)-180/13
for s,nm in((1,'top'),(-1,'bot')):
    k=np.nonzero((n[:,2]*s>.6)&(n[:,2]*s<.985)&(abs(a)<4)&(r0>30.8)&(r0<35.3))[0];k=rng.choice(k,8000)
    f=lambda p:np.hypot(np.hypot(P[k,0]-p[3],P[k,1]-p[4])-p[0],z[k]-p[1])-p[2]
    p,e=gn(f,[29,-9.7 if s>0 else 15.5,15.5,0,0]);print(nm,'bevel r0,z0,R,cx,cy',p.round(3),np.median(abs(e)).round(4),'plane z',p[1]+s*p[2])
q=P[:,:2]-ct;r=np.hypot(*q.T);b=np.radians((th-tp)%(360/13)-180/13);X=r*np.cos(b);Y=r*np.sin(b)
hz=abs(n[:,2])<.12
def prof(p,x,y):
    x1,R,a,L,R3=p;y=abs(y);u=np.array([-np.cos(a),np.sin(a)]);t=np.array([np.sin(a),np.cos(a)]);c=np.array([x1,0]);e2=c+R*u;c3=e2+L*t+R3*u
    d=np.c_[x,y];l=(d-e2)@t
    return np.where(l>L,np.hypot(*(d-c3).T)-R3,np.where(l>0,-(d-e2)@u,R-np.hypot(*(d-c).T)))
k=np.nonzero(hz&(z>1.6)&(z<4.2)&(r>27.5)&(r<35.65))[0];k=rng.choice(k,8000)
p,e=gn(lambda p:prof(p,X[k],Y[k]),[33.5,5.33,1.05,2.9,6.5]);print('tooth x1,R,a,L,R3',p.round(4),np.median(abs(e)).round(4),np.median(e).round(4))
# spline fillets: compare trapezoid with rounded corners
cs=np.array([-.015,-.011]);q=P[:,:2]-cs;rs=np.hypot(*q.T);ts=np.degrees(np.arctan2(q[:,1],q[:,0]));b=np.radians(abs((ts-1.99+12)%24-12))
x=rs*np.cos(b);y=rs*np.sin(b);m=hz&(z>1.5)&(z<7.3)&(rs<14);al=np.radians(30.95);d=y*np.cos(al)+(x-8.2103/.5996)*np.sin(al)
for l in np.arange(-1.9,.6,.1): # deviation from flank line vs. x
    kk=m&(abs(x-12-l)<.02)&(b<np.radians(11));print('%.1f: %.3f'%(12+l,np.median(d[kk]) if kk.sum() else 9),end='  ')
