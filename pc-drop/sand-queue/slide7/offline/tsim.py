import sys,pickle,math,numpy as np,time;sys.path.insert(0,'/tmp/hl');import hl
C=pickle.load(open('/tmp/hl/codes.pkl','rb'))
code,ins=C[('M_CV_ScrapeSim','ScrapeSim2')]
lines=code.splitlines();gi=[i for i,l in enumerate(lines) if l.startswith('#define GS(')][0]
lines[gi]='#define GS(q) (-clamp((q).y-600.0,0.0,2000.0)*0.7265)'
import importlib.util as iu
PATCH=len(sys.argv)>2
if PATCH:
    import lobpatch
code="\n".join(lines).replace('float W=25600.0;','float W=12800.0;')
if PATCH:code=lobpatch.patch(code)
WW=12800.0;N=512
exec(open('/tmp/s5/run6.py').read().split('def run(')[0].replace("exec(open('/tmp/s5/model6.py').read())","exec(open('/tmp/s5/model6.py').read())"))
ii,jj,X,Y,nat,D0,F0=setup(36)
# place model grid (X 0..4375, Y 0..3725) into world: wx=X-2200, wy=Y-300  (model slope top at fy=6 m -> wy=300... adjust)
P=np.zeros((N,N,4),np.float32)
j,i=np.meshgrid(np.arange(N),np.arange(N))
base=np.array([0.0,1500.0])-WW/2
qx=base[0]+(((j+0.5)/N*WW-base[0])/WW%1)*WW;qy=base[1]+(((i+0.5)/N*WW-base[1])/WW%1)*WW
mx=np.round((qx+2200)/25).astype(int);my=np.round((qy-600+600)/25).astype(int)
ok=(mx>=0)&(mx<176)&(my>=0)&(my<150)
P[...,0][ok]=D0[my[ok],mx[ok]];P[...,1][ok]=F0[my[ok],mx[ok]]
print('groove cells',(P[...,0]<-5).sum())
def prm(t,dt):
    return dict(DT=dt,PWX=0.0,PWY=0.0,CX=0.0,CY=1500.0,PX=0.0,PY=1500.0,UP=0.0,SX=0.0,SY=-2000.0,WX=0.0,WY=0.0,WD=0.0,T=t,DS=0.0,DR=1.0,VX=0.0,VY=0.0,TH=0.0,YW=0.0,TP=0.0,WZ=0.0,SVX=0.0,SVY=1.0,FVX=1.0,FVY=0.0,UX=0.0,UY=0.0,UZ=1.0)
Tr=np.zeros((4,4),np.float32);G=np.zeros((4,4),np.float32)
frames={};fps=int(sys.argv[1]) if len(sys.argv)>1 else 30;dt=1/fps;t0=time.time()
st=P.copy();m0=st[...,0].sum()
for f in range(int(3*fps)+1):
    if f in (0,fps,3*fps):frames[f//fps]=st.copy()
    for ps in range(2):
        st=hl.run(code,ins,{"P":st,"G":G,"Tr":Tr},prm(f*dt,dt),uvdims=(N,N)).copy()
print('time %.1fs mass change %.3f'%(time.time()-t0,st[...,0].sum()-m0))
np.savez('/tmp/hl/tsim_out%s.npz'%('_p' if PATCH else ''),f0=frames[0],f1=frames[1],f3=frames[3],qx=qx,qy=qy)
