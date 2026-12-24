import sys,pickle,math,numpy as np;sys.path.insert(0,'/tmp/hl');import hl,p9e
VAR,FPS,ROLL,JIT=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]);V=30000.0;TAG=sys.argv[5] if len(sys.argv)>5 else ''
C=pickle.load(open('/tmp/hl/codes_live9d.pkl','rb'));code,ins=C[('M_CV_ScrapeSim','ScrapeSim2')]
if VAR[0]=='E':code=p9e.ap(code,p9e.R)
if 'k' in VAR[1:]:code=code.replace('float k=lerp(','float k=0.0*lerp(')
if 'b' in VAR[1:]:code=code.replace('if(h>0.0&&D>-10.0){','if(false){')
if 'c' in VAR[1:]:code=code.replace('float so=max(s,0.0)/2.2+','float so=max(s,0.0)+')
if 'r' in VAR[1:]:code=code.replace('*lerp(saturate((s+swl)/swl),1.0,en);','*1.0;')
if 'w' in VAR[1:]:code=code.replace('-lerp(0.62,0.9,dmq)*(hh-ax)','-lerp(0.50,0.9,dmq)*(hh-ax)')
L=code.splitlines();gi=[i for i,l in enumerate(L) if l.startswith('#define GS(')][0];L[gi]='#define GS(q) (0.0)';code="\n".join(L)
N=1024;W=25600.0;st=np.zeros((N,N,4),np.float32);Z=np.zeros((4,4),np.float32)
R=60000.0;Cc=np.array([0.0,R])
def pose(t):
    phi=-math.pi/2+V*t/R
    sh=Cc+R*np.array([math.cos(phi),math.sin(phi)]);f=np.array([-math.sin(phi),math.cos(phi)]);l=np.array([-math.cos(phi),-math.sin(phi)]);return sh,f,l
rng=np.random.default_rng(7);T=0.55;ts=[0.0]
while ts[-1]<T:ts.append(ts[-1]+(1/FPS)*(1+JIT*(rng.random()*2-1)))
sh,f,l=pose(0);ptip=sh+l*400;pc=sh-f*6400
for k in range(1,len(ts)):
    t=ts[k];dt=ts[k]-ts[k-1];sh,f,l=pose(t);tip=sh+l*400;c=sh-f*6400
    rr=math.radians(ROLL);U=(-l*math.sin(rr)).tolist()+[math.cos(rr)];wd=100.0 if 0.08<t<0.48 else 0.0
    for ps in range(2):
        p=dict(DT=dt,PWX=ptip[0],PWY=ptip[1],CX=c[0],CY=c[1],PX=pc[0] if ps==0 else c[0],PY=pc[1] if ps==0 else c[1],UP=1.0 if ps==0 else 0.0,SX=sh[0],SY=sh[1],WX=tip[0],WY=tip[1],WD=wd,T=t,DS=0.0,DR=1.0,VX=f[0]*V,VY=f[1]*V,TH=0.0,YW=math.degrees(math.atan2(f[1],f[0])),TP=0.0,WZ=-100.0,SVX=-l[0],SVY=-l[1],FVX=f[0],FVY=f[1],UX=U[0],UY=U[1],UZ=U[2])
        st=hl.run(code,ins,{"P":st,"G":Z,"Tr":Z},p,uvdims=(N,N)).copy()
    ptip=tip.copy();pc=c
base=c-W/2;j,i=np.meshgrid(np.arange(N),np.arange(N));qx=base[0]+(((j+0.5)/N*W-base[0])/W%1)*W;qy=base[1]+(((i+0.5)/N*W-base[1])/W%1)*W
np.savez(f'/tmp/hl/t9e_{VAR}_{FPS}_{int(ROLL)}_{TAG}.npz',D=st[...,0],F=st[...,1],B=st[...,2],qx=qx,qy=qy);print('done',len(ts)-1,'frames')
