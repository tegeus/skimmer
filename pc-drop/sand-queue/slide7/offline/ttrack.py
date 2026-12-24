import sys,pickle,numpy as np;sys.path.insert(0,'/tmp/hl');import hl
C=pickle.load(open('/tmp/hl/codes.pkl','rb'))
tcode,tins=C[('M_CV_TrackSim','TrackSim')];fcode,fins=C[('M_CV_Sand','TrackTint')]
print(tins);print(fins)
Ws=25600.0;N=1024
def fine_map(shipx):
    # world-wrapped fine map, content in world coords
    j,i=np.meshgrid(np.arange(N),np.arange(N))
    u=(j+0.5)/N;v=(i+0.5)/N
    CX=shipx-6400.0;base=np.array([CX,0.0])-Ws/2
    qx=base[0]+((u*Ws-base[0])/Ws%1.0)*Ws;qy=base[1]+((v*Ws-base[1])/Ws%1.0)*Ws
    D=np.where((np.abs(qy-600)<150)&(qx<shipx)&(qx>-20000),-80.0,0.0)
    B=np.where((np.abs(qx+3000)<300)&(np.abs(qy-1500)<300),0.8,0.0)
    return np.dstack([D,np.zeros_like(D),B,np.zeros_like(D)]).astype(np.float32),CX
G=np.zeros((256,256),np.float32)
T=np.zeros((512,512,4),np.float32)
sx=0.0;vx=1000.0;dt=1/30;psx=sx;pvx=vx
for f in range(40):
    S,CX=fine_map(sx)
    prm=dict(CP=0.0,SX=sx,SY=0.0,VX=vx,VY=0.0,PSX=psx,PSY=0.0,PVX=pvx,PVY=0.0,CX=CX,CY=0.0,DT=dt,SO=1.0,TO=1.0,T=f*dt)
    out=hl.run(tcode,tins,{"P":T,"S":S,"G":G},prm,uvdims=(512,512))
    T=out.copy()
    psx,pvx=sx,vx;sx+=vx*dt
print("track R max %.3f mean %.5f  G max %.3f  cells R>0.5: %d  G>0.5: %d"%(T[...,0].max(),T[...,0].mean(),T[...,1].max(),(T[...,0]>0.5).sum(),(T[...,1]>0.5).sum()))
pts=np.array([[-3000,1500,0],[-5000,600,0],[-5000,3000,0],[-15000,600,0]],np.float32)
far=hl.run(fcode,fins,{"TK":T},dict(SX=sx,SY=0.0,VX=vx,VY=0.0,SO=1.0,TO=1.0),pix={"Cb":np.ones((4,3)),"WP":pts},npix=4)
print("far display tone at slid spot / groove / plain / old groove:",far[:,:3].round(3).tolist())
cp=hl.run(tcode,tins,{"P":T,"S":S,"G":G},dict(prm,CP=1.0),uvdims=(512,512))
print("copy pass identical:",np.allclose(cp[...,:2],T[...,:2]))
