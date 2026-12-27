import sys,numpy as np,importlib
sys.path.insert(0,'/tmp/p23');sys.path.insert(0,'/tmp/g21')
import poff,turn,plume_hlsl as OLD,plume_hlsl23 as NEW
P=turn.path(V0=380,V1=300,wdeg=95);prm,info=turn.bp3(P)
i=int(round((P["pre"]+4.0)/(P["t"][1]-P["t"][0])));sh=np.r_[P["x"][i],1.5];vel=P["V"][i]*P["f"][i]
p=dict(prm,TT=100.0+P["pre"]+4.0);cam=sh+np.r_[-40000/100,0,30]
poff.G=OLD;a=poff.run(p,sh,cam,vel)
poff.G=NEW;b=poff.run(p,sh,cam,vel,kv=dict(THV=1e9))
c=poff.run(p,sh,cam,vel)
va=a[1][:,0]>0.002;vb=b[1][:,0]>0.002;vc=c[1][:,0]>0.002
print("visible old/new/new-thinned",va.sum(),vb.sum(),vc.sum(),"mismatch",(va!=vb).sum())
m=va&vb;print("max pos diff m",np.abs(a[0][m]-b[0][m]).max(),"Q diff",np.abs(a[1][m]-b[1][m]).max(0))
d=np.abs(a[0]-b[0]).max((1,2));d[~m]=0;k=np.argsort(-d)[:5]
for j in k:print(j,d[j],a[0][j][0],b[0][j][0],a[1][j],np.isfinite(a[0][j]).all())
print("n bad >0.01",(d>0.01).sum())
