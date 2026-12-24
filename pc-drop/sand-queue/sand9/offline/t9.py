import sys,pickle,math,numpy as np;sys.path.insert(0,'/tmp/hl');import hl,p9,p9b
C=pickle.load(open('/tmp/hl/codes.pkl','rb'));code,ins=C[('M_CV_ScrapeSim','ScrapeSim2')]
V9=sys.argv[1]=="9";BASE=float(sys.argv[2]) if len(sys.argv)>2 else 0.0
if V9:code=p9b.patch(code,float(sys.argv[4]) if len(sys.argv)>4 else 1.0)
lines=code.splitlines();gi=[i for i,l in enumerate(lines) if l.startswith('#define GS(')][0]
lines[gi]='#define GS(q) (%f)'%BASE;code="\n".join(lines)
N=1024;st=np.zeros((N,N,4),np.float32);Tr=np.zeros((4,4),np.float32);G=Tr
V=4000.0;dt=1/30;tip=np.array([-3000.0,400.0]);ptip=tip.copy();ship=np.array([-3000.0,0.0]);roll=math.radians(float(sys.argv[3]) if len(sys.argv)>3 else 40)
for f in range(70):
    wd=100.0 if f<12 else 0.0
    for ps in range(2):
        p=dict(DT=dt,PWX=ptip[0],PWY=ptip[1],CX=ship[0]-6400,CY=0.0,PX=ship[0]-6400,PY=0.0,UP=1.0 if ps==0 else 0.0,SX=ship[0],SY=ship[1],WX=tip[0],WY=tip[1],WD=wd,T=f*dt,DS=0.0,DR=1.0,VX=V,VY=0.0,TH=0.0,YW=0.0,TP=0.0,WZ=BASE-100.0,SVX=0.0,SVY=1.0,FVX=1.0,FVY=0.0,UX=0.0,UY=-math.sin(roll),UZ=math.cos(roll))
        st=hl.run(code,ins,{"P":st,"G":G,"Tr":Tr},p,uvdims=(N,N)).copy()
    if f<12:ptip=tip.copy();tip=tip+np.array([V*dt,0])
    if f in (11,69):
        D=st[...,0];gy,gx=np.gradient(D,25.0);sl=np.degrees(np.arctan(np.hypot(gx,gy)));m=np.abs(D)>3
        print(f,'D %.0f..%.0f mass %.0f | slope p95 %.1f max %.1f deg'%(D.min(),D.max(),D.sum(),np.percentile(sl[m],95),sl[m].max()))
np.save('/tmp/hl/t9_%s_%d_%s.npy'%(sys.argv[1],int(BASE),sys.argv[3] if len(sys.argv)>3 else '40'),st[...,0])
