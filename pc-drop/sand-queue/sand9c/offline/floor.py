import numpy as np,sys
d=np.load(sys.argv[1]);D=d['D'];qx=d['qx'];qy=d['qy']
r=np.hypot(qx,qy-60000)-60000;th=np.arctan2(qx,60000-qy)*60000
best=None
for r0 in range(-1100,-200,25):
    m=(np.abs(r-r0)<13)&(D<-5)
    if m.sum()>200:
        v=D[m].mean()
        if best is None or v<best[1]:best=(r0,v)
r0=best[0];m=(np.abs(r-r0)<13)&(D<-5);a=th[m];v=D[m];o=np.argsort(a);a=a[o];v=v[o]
bins=np.arange(a.min(),a.max(),50);idx=np.digitize(a,bins)
pr=np.array([v[idx==i].mean() for i in range(1,len(bins)) if (idx==i).any()])
print(sys.argv[1],'floor r',r0,'mean %.0f std %.1f'%(pr.mean(),pr[20:-20].std()))
