import sys,pickle,math,numpy as np;sys.path.insert(0,'/tmp/hl');import hl,p9c,p9d
from PIL import Image,ImageDraw
VAR,FPS,ROLL,V=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
C=pickle.load(open('/tmp/hl/codes_s9.pkl','rb'));code,ins=C[('M_CV_ScrapeSim','ScrapeSim2')]
if VAR in 'bd':code=p9c.ap(code,p9c.R)
if VAR=='d':code=p9d.ap(code,p9d.R)
lines=code.splitlines();gi=[i for i,l in enumerate(lines) if l.startswith('#define GS(')][0];lines[gi]='#define GS(q) (0.0)';code="\n".join(lines)
N=1024;W=25600.0;dt=1/FPS;st=np.zeros((N,N,4),np.float32);Z=np.zeros((4,4),np.float32)
R=60000.0;Cc=np.array([0.0,R]);phi=-math.pi/2
def pose(phi):
    sh=Cc+R*np.array([math.cos(phi),math.sin(phi)]);f=np.array([-math.sin(phi),math.cos(phi)]);l=np.array([-math.cos(phi),-math.sin(phi)])
    return sh,f,l
sh,f,l=pose(phi);tip=sh+l*400;ptip=tip.copy();pc=sh-f*6400
T=0.8;nf=int(T*FPS)
for k in range(nf):
    sh,f,l=pose(phi);tip=sh+l*400;c=sh-f*6400
    rr=math.radians(ROLL);U=(-l*math.sin(rr)).tolist()+[math.cos(rr)]
    for ps in range(2):
        p=dict(DT=dt,PWX=ptip[0],PWY=ptip[1],CX=c[0],CY=c[1],PX=pc[0] if ps==0 else c[0],PY=pc[1] if ps==0 else c[1],UP=1.0 if ps==0 else 0.0,SX=sh[0],SY=sh[1],WX=tip[0],WY=tip[1],WD=100.0,T=k*dt,DS=0.0,DR=1.0,VX=f[0]*V,VY=f[1]*V,TH=0.0,YW=math.degrees(math.atan2(f[1],f[0])),TP=0.0,WZ=-100.0,SVX=-l[0],SVY=-l[1],FVX=f[0],FVY=f[1],UX=U[0],UY=U[1],UZ=U[2])
        st=hl.run(code,ins,{"P":st,"G":Z,"Tr":Z},p,uvdims=(N,N)).copy()
    ptip=tip.copy();pc=c;phi+=V*dt/R
# world coords of texels for final window
base=c-W/2;j,i=np.meshgrid(np.arange(N),np.arange(N));qx=base[0]+(((j+0.5)/N*W-base[0])/W%1)*W;qy=base[1]+(((i+0.5)/N*W-base[1])/W%1)*W
D=st[...,0];np.savez(f'/tmp/hl/t9r_{VAR}_{FPS}_{int(ROLL)}.npz',D=D,F=st[...,1],B=st[...,2],qx=qx,qy=qy)
# resample to regular grid (rows=y, cols=x)
o=np.argsort(qy[:,0]);o2=np.argsort(qx[0]);D=D[o][:,o2];X=qx[0][o2];Y=qy[o][:,0]
m=np.abs(D)>2;ys,xs=np.nonzero(m)
if len(ys)==0:print('nothing cut');sys.exit()
y0,y1,x0,x1=max(ys.min()-30,0),min(ys.max()+30,N),max(xs.min()-30,0),min(xs.max()+30,N)
d=D[y0:y1,x0:x1].astype(np.float32);gy,gx=np.gradient(d,25.0)
n=np.dstack([-gx,-gy,np.ones_like(d)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
el=math.radians(28);az=math.radians(200);L=np.array([math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)])
sh_=np.clip((n*L).sum(2),0,1)
# cast shadows by marching
hh=d.copy();shadow=np.ones_like(d);step=np.array([L[1],L[0]])/math.hypot(L[0],L[1]);rise=math.tan(el)*25.0
for s in range(1,80):
    yy=(np.arange(d.shape[0])[:,None]+step[0]*s).round().astype(int);xx=(np.arange(d.shape[1])[None,:]+step[1]*s).round().astype(int)
    ok=(yy>=0)&(yy<d.shape[0])&(xx>=0)&(xx<d.shape[1]);hv=np.where(ok,hh[np.clip(yy,0,d.shape[0]-1),np.clip(xx,0,d.shape[1]-1)],-1e9)
    shadow=np.where(hv>hh+rise*s,0.0,shadow)
lit=0.38+0.85*sh_*shadow
base_c=np.array([0.78,0.6,0.42]);dpt=np.clip(-d/60,0,1)[...,None];tone=0.35 if VAR in 'bd' else 1.0
col=base_c*(1-dpt*tone*(1-np.array([0.84,0.80,0.75])))*lit[...,None]
im=Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8)[::-1]).resize(((x1-x0)*2,(y1-y0)*2),Image.BILINEAR)
ImageDraw.Draw(im).text((5,5),f'{ {"b":"sand9b","d":"sand9c"}.get(VAR,"sand9")} {FPS} fps {int(ROLL)} deg {V/100:.0f} m/s, sun 28 deg',fill=(0,0,0))
im.save(f'/tmp/hl/t9r_{VAR}_{FPS}_{int(ROLL)}.png');print('saved',im.size,'D',d.min(),d.max())
