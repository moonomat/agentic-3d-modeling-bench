import numpy as np
from m3 import P,n,A
z=P[:,2];r=np.hypot(P[:,0],P[:,1])
# tooth bevel: z vs r at three |angle| offsets; plus edge roundness & per-tooth variation
tp=7.6228;a=(np.degrees(np.arctan2(P[:,1],P[:,0]))-tp+180/13)%(360/13)-180/13
print('bevel z vs r')
for ro in np.arange(29,35.9,.4):
    o=[]
    for s in(1,-1):
        for lo,hi in((0,1),(1.5,3)):
            k=(abs(r-ro)<.08)&(n[:,2]*s>.4)&(abs(a)>=lo)&(abs(a)<hi);o.append(np.median(z[k]) if k.sum()>3 else np.nan)
    print('%.1f'%ro,np.round(o,2))
tt=np.degrees(np.arctan2(P[:,1],P[:,0]))
print('per tooth z at r=34 top/bot, tip r')
for i in range(13):
    d=(tt-(tp+i*360/13)+180)%360-180
    k=(abs(d)<2)&(abs(r-34)<.15);kt=(abs(d)<1.2)&(abs(n[:,2])<.12)&(r>35);print(i,round(np.median(z[k&(n[:,2]>.4)]),2),round(np.median(z[k&(n[:,2]<-.4)]),2),round(np.median(r[kt]),2))
# dedicated plate z by polar position (tilt)
k=(n[:,2]>.995)&(r>18.5)&(r<28)&(abs(z-5.83)<.15)
for i in range(8):
    kk=k&(((tt+180)//45).astype(int)==i);print(np.round(np.median(z[kk]),3),end=' ')
