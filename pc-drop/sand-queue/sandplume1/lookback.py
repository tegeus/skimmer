import sys,math,numpy as np
sys.path.insert(0,'/tmp/sp1');import sppre as S,sandplume_hlsl as H
from PIL import Image
kv=dict(H.KV,**eval(sys.argv[1]));d=S.d
i=int(np.argmin(abs(d.t.values-1.6)));r=d.iloc[i]
cx,cy=d.ActShipX.values[(d.t>0.6)&(d.t<3.0)].mean(),d.ActShipY.values[(d.t>0.6)&(d.t<3.0)].mean()
wx,wy=r.WingX,r.WingY;dx,dy=wx-cx,wy-cy;L=math.hypot(dx,dy);ux,uy=dx/L,dy/L
p=(wx+ux*80000,wy+uy*80000,r.ShipZ+4000);yaw=math.degrees(math.atan2(-uy,-ux))
ims=[S.render(t,kv,'lookback 800 m '+sys.argv[3]+' t%.1f'%t,CAM=dict(p=p,yaw=yaw,pitch=6.0,fov=60)) for t in (2.2,3.6,5.6)]
W=Image.new('RGB',(S.Wd*3,S.Hd))
for j,im in enumerate(ims):W.paste(im,(j*S.Wd,0))
W.save(sys.argv[2],quality=86)
