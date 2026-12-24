import sys,numpy as np,math
d=np.load(sys.argv[1]);D=d['D'];qx=d['qx'];qy=d['qy']
# path: circle centre (0,60000) R 60000; radial distance gives cross-groove coordinate
r=np.hypot(qx-0,qy-60000)-60000
m=np.abs(D)>0.5
rs=r[m];Ds=D[m]
bins=np.arange(-1200,1201,25);idx=np.digitize(rs,bins)
prof=[(bins[i-1],np.median(Ds[idx==i])) for i in range(1,len(bins)) if (idx==i).sum()>50]
cut=[b for b,v in prof if v<-5];print('cut width m %.1f'%((max(cut)-min(cut)+25)/100) if cut else 'none','min %.0f'%min(v for b,v in prof))
print(' '.join('%d:%.0f'%(b,v) for b,v in prof if abs(v)>2))
p=dict(prof);ks=sorted(p);sl=[abs(p[ks[i+1]]-p[ks[i]])/25 for i in range(len(ks)-1)];print('max wall slope deg %.0f'%math.degrees(math.atan(max(sl))))
