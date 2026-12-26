import numpy as np, json
from lsq import least_squares
HW,YB,YF=.3805,.1675,-.1455; XI=HW-.038; Y1,Y2=YF+.038,YB-.038; XR=HW-.007; yf=YF+.0035; YP=YB-.0056
S=[.096+i*(1.534-.096)/4 for i in range(5)]; g=.0535; n=np.nan; C=.4025; D=.1675; ZT=1.886
V={
'02':((963,2000),[-1.2,-2.2,1.5],[
 (342,96,-C,-D,1.905),(198,140,-C,D,1.905),(914,163,C,-D,1.905),(348.6,1744,-HW,YF,g),(832,1617,XI,YF,g),(853,1612,HW,YF,g),
 (234,1667,-HW,Y2,g),(223.4,1659,-HW,YB,g),(858,466,XI,yf,S[4]),(858,494,XI,yf,S[4]-.034),(851,757,XI,yf,S[3]),(837,1320,XI,yf,S[1])]),
'03':((1049,2000),[0,-3,1.4],[
 (112,107,-C,-D,1.905),(936,110,C,-D,1.905),(175,454,-XI,yf,S[4]),(175,486,-XI,yf,S[4]-.034),(873,456,XI,yf,S[4]),
 (175,1467,-XI,yf,S[1]),(870,1465,XI,yf,S[1]),(175,1830,-XI,yf,.065),(867,1823,XI,yf,.065),(134,n,-HW,YF,1.),(911,n,HW,YF,1.),
 (200,1080,-XI,YP,S[2]),(843,1078,XI,YP,S[2]),(203,1690,-XI,YP,S[0]),(836,1687,XI,YP,S[0]),(200,1387,-XI,YP,S[1]),(836,1384,XI,YP,S[1])]),
'08':((748,2000),[-3,0,1.3],[
 (549,110,-C,-D,1.905),(215,113,-C,D,1.905),(253,782,-XR,Y2,S[3]+.0095),(253,823,-XR,Y2,S[3]-.0335),(487,782,-XR,Y1,S[3]+.0095),
 (252,1793,-XR,Y2,S[0]+.0095),(487,1834,-XR,Y1,.065),(253,1121,-XR,Y2,S[2]+.0095),(253,1162,-XR,Y2,S[2]-.0335),(526,n,-HW,YF,.8),(215,n,-HW,YB,.8),
 (448,n,XI,Y1,1.45),(476.6,n,XI,YF,1.45),(253,739,XR-.02,Y2,S[3]+.0095)]),
'10':((1105,2000),[0,3,1.4],[
 (937,135,-C,D,1.905),(184,133,C,D,1.905),(227,464,.3535,YB,S[4]-.003),(893,464,-.3535,YB,S[4]-.003),(227,1434,.3535,YB,S[1]-.003),
 (893,1434,-.3535,YB,S[1]-.003),(227,1765,.3535,YB,.079),(203,1789,HW,YB,g),(917,1789,-HW,YB,g)]),
}
def R(c,yaw,pit,rol):
    f=np.array([np.cos(pit)*np.sin(yaw),np.cos(pit)*np.cos(yaw),np.sin(pit)])
    r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f)
    return np.array([np.cos(rol)*r+np.sin(rol)*u,-np.sin(rol)*r+np.cos(rol)*u,-f])
out={}
for k,(sz,c0,pts) in V.items():
    P=np.array(pts);W,H=sz
    def proj(q,X):
        M=R(None,*q[3:6]);c=(X-q[:3])@M.T
        return np.c_[W/2+q[8]*100+q[6]*1000*c[:,0]/-c[:,2],H/2+q[9]*100-q[7]*1000*c[:,1]/-c[:,2]]
    def res(q):
        e=np.nan_to_num(proj(q,P[:,2:])-P[:,:2]).ravel()
        return np.r_[e,(q[8])*2,(q[9])*2,(q[6]/q[7]-1)*20,((np.hypot(*q[:2])-3.4)*3),(q[2]-1.4)*3]
    yaw=np.arctan2(-c0[0],-c0[1])
    b=None
    for d in(1,1.4,2):
        c=np.array(c0)*[d,d,1]
        s=least_squares(res,[*c,yaw,-.1,0,np.hypot(c[0],c[1])*.94,np.hypot(c[0],c[1])*.94,0,0],loss='soft_l1',f_scale=3,max_nfev=2000)
        if b is None or s.cost<b.cost:b=s
    q=b.x;e=proj(q,P[:,2:])-P[:,:2]
    print(k,np.round(q,3).tolist(),'rms',np.sqrt(np.nanmean(e**2)).round(2));print(np.round(e,1).tolist())
    out[k]=dict(W=W,H=H,M=R(None,*q[3:6]).tolist(),c=q[:3].tolist(),fx=q[6]*1000,fy=q[7]*1000,cx=q[8]*100,cy=q[9]*100)
json.dump(out,open('/work/build/cams.json','w'))
