import numpy as np
_z=np.load('/work/scripts/tri.npz');_C=np.load('/work/scripts/ctr.npy')
P=_z['c'].copy();P[:,:2]-=_C;n=_z['n'];A=_z['A']
def phase(k,c,N):
    q=P[k,:2]-c;r=np.hypot(*q.T);t=np.arctan2(q[:,1],q[:,0]);return np.degrees(np.angle((A[k]*(r-r.mean())*np.exp(1j*N*t)).sum()))/N
