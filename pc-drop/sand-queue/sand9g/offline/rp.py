import sys,csv,math,pickle,numpy as np;sys.path.insert(0,'/tmp/hl');import hl,p9e
CSV,T0,T1,VAR,TAG=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],sys.argv[5]
rows=[{k:float(v) for k,v in r.items()} for r in csv.DictReader(open(CSV))]
code=open('/tmp/livez/M_CV_ScrapeSim__ScrapeSim2.hlsl',encoding='utf-8').read();code="\n".join(l for l in code.splitlines() if not l.startswith('// asset'))
ins=['DT','PWX','PWY','UV','P','G','Tr','CX','CY','PX','PY','UP','SX','SY','WX','WY','WD','T','DS','DR','VX','VY','TH','YW','TP','WZ','SVX','SVY','FVX','FVY','UX','UY','UZ']
if VAR in('E','F','G','R','N'):code=p9e.ap(code,p9e.R)
if VAR in('F','G','R'):
    import p9f;code=p9e.ap(code,p9f.R)
if VAR=='N':
    import p9g;code=p9e.ap(code,p9g.R)
if VAR=='G':
    import p9g;code=p9e.ap(code,p9g.R)
code=code.replace('1.0-smoothstep(15000.0,17000.0,max(rs.x,rs.y))','1.0')
sec=[r for r in rows if T0<=r['t']<=T1]
tx=np.array([r['WingX'] for r in sec]);ty=np.array([r['WingY'] for r in sec])
CX,CY=(tx.min()+tx.max())/2,(ty.min()+ty.max())/2
assert tx.max()-tx.min()<22000 and ty.max()-ty.min()<22000,(tx.ptp(),ty.ptp())
A=np.load('/tmp/atl/atlas.npy');TVM=[0,1,2,1,3,2,3,0,2,1,1,0,3,1,2,3,2,1,0,1,1,3,2,3,0]
def tvk(a):c=math.floor(a/204800+0.5);return int(c-5*math.floor(c/5))
v=TVM[tvk(CY)*5+tvk(CX)]
ux=lambda x:((x/204800+0.5)%1+0.000244140625+v)*0.25*8192;vy=lambda y:((y/204800+0.5)%1-0.000244140625)*2048
x0=int(ux(CX-15000))-4;x1=int(ux(CX+15000))+4;y0=int(vy(CY-15000))-4;y1=int(vy(CY+15000))+4
assert x1>x0 and y1>y0
crop=A[y0:y1,x0:x1].copy();w,h=x1-x0,y1-y0
L=code.splitlines();gi=[i for i,l in enumerate(L) if l.startswith('#define GS(')][0]
L[gi]=f'#define GS(q) Texture2DSampleLevel(G,GSampler,float2((((frac((q).x/204800.0+0.5)+0.000244140625+{v}.0)*0.25*8192.0)-{x0}.0)/{w}.0,((frac((q).y/204800.0+0.5)-0.000244140625)*2048.0-{y0}.0)/{h}.0),0).r'
code="\n".join(L)
N=1024;Wd=25600.0;st=np.zeros((N,N,4),np.float32);Z=np.zeros((4,4),np.float32)
run=[r for r in rows if T0-0.05<=r['t']<=T1+0.6]
for r in run:
    tp=max(0.0,min(1.0,1-(r['z']-r['ground_z'])/220.0))
    for ps in range(2):
        p=dict(DT=r['SimDT'],PWX=r['WingPX'],PWY=r['WingPY'],CX=CX,CY=CY,PX=CX,PY=CY,UP=1.0 if ps==0 else 0.0,SX=r['ShipX'],SY=r['ShipY'],WX=r['WingX'],WY=r['WingY'],WD=r['WingDig'] if r['t']<=T1 else 0.0,T=r['t'],DS=0.0,DR=r['SandDry'],VX=r['ShipVX'],VY=r['ShipVY'],TH=r['Thrust'],YW=r['yaw'],TP=tp,WZ=r['WingZ'],SVX=r['WingSX'],SVY=r['WingSY'],FVX=r['WingFX'],FVY=r['WingFY'],UX=r['WingUX'],UY=r['WingUY'],UZ=r['WingUZ'])
        st=hl.run(code,ins,{"P":st,"G":crop,"Tr":Z},p,uvdims=(N,N)).copy()
base=np.array([CX,CY])-Wd/2;j,i=np.meshgrid(np.arange(N),np.arange(N));qx=base[0]+(((j+0.5)/N*Wd-base[0])/Wd%1)*Wd;qy=base[1]+(((i+0.5)/N*Wd-base[1])/Wd%1)*Wd
g=np.zeros((N,N),np.float32)
gx=(np.array([ux(x) for x in qx[0]])-x0-0.5);gy=(np.array([vy(y) for y in qy[:,0]])-y0-0.5)
from scipy.ndimage import map_coordinates
GX,GY=np.meshgrid(gx,gy);g=map_coordinates(crop,[GY,GX],order=1)
np.savez(f'/tmp/hl/rp_{TAG}_{VAR}.npz',D=st[...,0],F=st[...,1],B=st[...,2],qx=qx,qy=qy,G=g,tx=np.array([r['WingX'] for r in run if r['t']<=T1 and r['WingDig']>2]),ty=np.array([r['WingY'] for r in run if r['t']<=T1 and r['WingDig']>2]))
print('done frames',len(run),'tile',v)
