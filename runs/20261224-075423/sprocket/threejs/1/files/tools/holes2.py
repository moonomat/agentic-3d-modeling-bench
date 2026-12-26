import numpy as np
from scanlib import sl,circ
H=np.array([[20.793,-4.064],[17.932,11.77],[4.75,21.107],[-11.216,18.225],[-20.1,5.01],[-17.468,-10.762],[-4.427,-20.161],[11.556,-17.3]])
A=[]
for z in (.06,.12,5.72,5.76,3):
    q=sl(z);o=[]
    for h in H:
        k=np.hypot(*(q-h).T)<3.35
        for _ in range(3): c=circ(q[k]);e=abs(np.hypot(*(q-np.array(c[:2])).T)-c[2]);k=e<.15
        o.append(c[:3])
    o=np.array(o);A.append(o);print(z,'offset from bore',(o[:,:2]-H).round(3).tolist(),o[:,2].round(2))
M=np.mean([a[:,:2] for a in A[:4]],0)
print('chamfer centres',M.round(3).tolist())
v=M-[.045,.505];print('R',np.hypot(*v.T).round(3),'ang',((np.degrees(np.arctan2(v[:,1],v[:,0])))%45).round(2)); print('mean centre',M.mean(0))
