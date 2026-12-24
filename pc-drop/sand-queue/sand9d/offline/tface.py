import sys,pickle,math,time,numpy as np;sys.path.insert(0,'/tmp/hl');import hl,p9d
VAR,FPS,V=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]);THR=float(sys.argv[4]) if len(sys.argv)>4 else 0.0
C=pickle.load(open('/tmp/hl/codes_live9c.pkl' if VAR in 'LM' else '/tmp/hl/codes_s9b.pkl','rb'));code,ins=C[('M_CV_ScrapeSim','ScrapeSim2')]
if VAR=='d':code=p9d.ap(code,p9d.R)
if VAR=='M':code=p9d.ap(code,[('Fl),Fs*saturate((lob-0.15)*2.5)));','Fl),Fs));')])
L=code.splitlines();gi=[i for i,l in enumerate(L) if l.startswith('#define GS(')][0]
L[gi]='#define GS(q) (1600.0-clamp((q).y-600.0,0.0,2000.0)*0.7265)';code="\n".join(L).replace('float W=25600.0;','float W=12800.0;')
N=512;W=12800.0;CX,CY=0.0,3000.0;dt=1/FPS
st=np.zeros((N,N,4),np.float32);Z=np.zeros((4,4),np.float32)
SY,tipy=(500.0,900.0) if THR==0 else (1000.0,1400.0);rr=math.radians(30)
x0=-4000.0 if V>20000 else (-3000.0 if V>5000 else -1500.0);xs=x0;ptip=None;out={};t0=time.time();nf=int(3.6*FPS)
for k in range(nf):
    t=k*dt;xe=-x0;sx=min(x0+V*t,xe);on=x0+V*t<xe
    tip=np.array([sx,tipy]);pt=ptip if ptip is not None else tip-np.array([V*dt,0])
    gz=1600.0-min(max(tipy-600,0),2000)*0.7265
    for ps in range(2):
        p=dict(DT=dt,PWX=pt[0],PWY=pt[1],CX=CX,CY=CY,PX=CX,PY=CY,UP=1.0 if ps==0 else 0.0,SX=sx,SY=SY,WX=tip[0],WY=tip[1],WD=(100.0 if on else 0.0)*(0.0 if THR>0 else 1.0),T=t,DS=0.0,DR=1.0,VX=V if on else 0.0,VY=0.0,TH=THR,YW=0.0,TP=THR,WZ=gz-100.0,SVX=0.0,SVY=-1.0,FVX=1.0,FVY=0.0,UX=0.0,UY=math.sin(rr),UZ=math.cos(rr))
        st=hl.run(code,ins,{"P":st,"G":Z,"Tr":Z},p,uvdims=(N,N)).copy()
    ptip=tip.copy()
    for ts in (0.5,1.5,3.5) if V>20000 else (1.5,2.5,3.5):
        if abs(t-ts)<dt/2:out['t%.1f'%ts]=st.copy()
    if k==2:print('per frame %.1fs'%((time.time()-t0)/3),flush=True)
j,i=np.meshgrid(np.arange(N),np.arange(N));base=np.array([CX,CY])-W/2
qx=base[0]+(((j+0.5)/N*W-base[0])/W%1)*W;qy=base[1]+(((i+0.5)/N*W-base[1])/W%1)*W
np.savez(f'/tmp/hl/'+(sys.argv[5] if len(sys.argv)>5 else 'tface')+f'_{VAR}_{FPS}_{int(V/100)}{"e" if THR>0 else ""}.npz',qx=qx,qy=qy,**out);print('done %.0fs mass'%(time.time()-t0),st[...,0].sum())
