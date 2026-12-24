import sys,pickle,numpy as np;sys.path.insert(0,'/tmp/hl');import hl
C=pickle.load(open('/tmp/hl/codes.pkl','rb'))
exec(open('/tmp/hl/ttrack.py').read().split('G=np.zeros')[0].split('print(fins)')[1])
tc,ti=C[('M_CV_TrackSim','TrackSim7')];cc,ci=C[('M_CV_TrackCopy','TrackCopy')];fc,fi=C[('M_CV_Sand','TrackTint')];nc,ni=C[('M_CV_SandNear','ScrapeTint')];sc,si=C[('M_CV_ScrapeSim','ScrapeSim2')]
print('inputs',ti,ci,fi,ni,sep='\n')
G=np.zeros((256,256),np.float32);T0=np.zeros((512,512,4),np.float32);sx=0.0;vx=1000.0;dt=1/30;psx=sx;pvx=vx
for f in range(30):
    S,CX=fine_map(sx)
    T1=hl.run(tc,ti,{"P":T0,"S":S,"G":G},dict(SX=sx,SY=0.0,VX=vx,VY=0.0,PSX=psx,PSY=0.0,PVX=pvx,PVY=0.0,CX=CX,CY=0.0,DT=dt,SO=1.0,TO=1.0,T=f*dt,DB=0.0),uvdims=(512,512)).copy()
    T0=hl.run(cc,ci,{"P":T1},{},uvdims=(512,512)).copy()
    psx,pvx=sx,vx;sx+=vx*dt
print("Track0 after chain: R max %.2f G max %.2f"%(T0[...,0].max(),T0[...,1].max()))
pts=np.array([[-3000,1500,0],[-5000,600,0],[-5000,3000,0]],np.float32)
for db in (0.0,1.0):
    far=hl.run(fc,fi,{"TK":T0},dict(SX=sx,SY=0.0,VX=vx,VY=0.0,SO=1.0,TO=1.0,TDB=db),pix={"Cb":np.ones((3,3)),"WP":pts},npix=3)
    print("far TDB",db,far[:,:3].round(3).tolist())
# near tint at the same points (outside fine relief band) incl. debug
S,CX=fine_map(sx)
prm=dict(CX=CX,CY=0.0,SO=1.0,T=1.0,DBG=0.0,DTV=0.033,SX=sx,SY=0.0,VX=vx,VY=0.0,TO=1.0,TDB=0.0)
for db in (0.0,1.0):
    prm['TDB']=db
    nr=hl.run(nc,ni,{"P":S,"TK":T0},prm,pix={"Cb":np.ones((3,3)),"WP":pts,"Ng":np.tile([0,0,1.0],(3,1))},npix=3)
    print("near TDB",db,nr[:,:3].round(3).tolist())
