import sys,numpy as np,re
sys.path.insert(0,'/tmp/t21b');sys.path.insert(0,'/tmp/hl')
import off2,grains_hlsl as OLD,grains_hlsl21b as NEW
cam=(-85.0,0,29.0)
KV0=dict(OLD.KV)
off2.G=OLD;a=off2.run(150,cam)
off2.G=NEW;b=off2.run(150,cam,kv=KV0)
va=a[1][:,0]>0.002;vb=b[1][:,0]>0.002;m=va&vb
print("vis",va.sum(),vb.sum(),"mismatch",(va!=vb).sum(),"pos",np.abs(a[0][m]-b[0][m]).max(),"Q",np.abs(a[1][m]-b[1][m]).max(0))
# boost compile test
src=open('cv_sandgrains21b.py').read();i=src.index('def addboost');j=src.index('import re',i)
ns={'re':re,'BOOST':True,'KBF':1.0,'KBR':1.0,'KBU':0.8};exec(src[i:j],ns)
c=ns['addboost'](NEW.INFO3)
import hl;r=hl.run(NEW.fill(NEW.fillp(c,NEW.PK),NEW.KV,off2.SUN),NEW.INS+["QS","QK","QT1"],{},dict(VX=15000.0,VY=0.0,WZ=-150.0,WD=150.0,DRY=1.0,TT=100.0,CS=98.5,LD=100.0,PS=-50,PE=-49,HX=0.0,HY=-1500.0,HZ=-150.0,HD=150.0,HVX=15000.0,HVY=0.0,PX=0,PY=0,PZ=0,PD=0,PVX=0,PVY=0,QS=0.8,QK=0.0,QT1=100.0),pix=dict(D=off2.Dq,E=off2.Eq,P=np.zeros((80000,3)),CP=np.tile(np.array(cam)*100,(80000,1)),W0=np.zeros((80000,3)),U=np.full((80000,2),0.5,np.float32)),npix=80000)
print("boost compiles, visible",(r[:,0]>0.002).sum())
