import sys,numpy as np,pandas as pd
sys.path.insert(0,'/tmp/hop');import parse
def conv(fn):
    d=parse.load(fn).copy()
    r=np.radians(d.Roll.values);y=np.radians(d.Yaw.values)
    best=None
    for s in (1,-1):
        lz=-800*np.cos(r)+s*700*np.sin(r)*-1
        ly=s*700*np.cos(r)
        wx=d.ShipX-ly*np.sin(y);wy=d.ShipY+ly*np.cos(y);wz=d.ShipZ+lz
        if best is None:best=[wx,wy,wz]
        else:
            m=wz<best[2];best=[np.where(m,wx,best[0]),np.where(m,wy,best[1]),np.where(m,wz,best[2])]
    d['WingX'],d['WingY'],d['WingZ']=best
    d['ThrT']=d.GameT;d['ActShipX']=d.ShipX;d['ActShipY']=d.ShipY
    return d
if __name__=='__main__':
    for i in (1,2,3):
        d=conv(f'/mnt/project-files/sp3b_inv_{i}_log.txt');d.to_csv(f'/tmp/sp4/inv{i}.csv',index=False)
        T=d.ThrT.values;wz=d.WingZ.values;wd=d.WingDig.values;sp=np.hypot(d.VelX,d.VelY).values
        vz=np.r_[0,np.diff(wz)/np.maximum(np.diff(T),1e-3)];szv=np.r_[0,np.diff(d.ShipZ.values)/np.maximum(np.diff(T),1e-3)]
        lvz=0;out=[]
        for j in range(1,len(d)):
            air=wd[j]<=20;pair=wd[j-1]<=20
            if (not air) and pair and lvz<-1200:out.append((round(T[j],2),round(-lvz/100),round(sp[j]/100),round(szv[j-1]/100)))
            lvz=min(lvz,vz[j]) if air else 0
        print(i,len(d),'landings (t, wing vz m/s, speed m/s, ship vz m/s):',out)
