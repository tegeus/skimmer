import sys,pickle,math,numpy as np;sys.path.insert(0,'/tmp/hl');import hl
C=pickle.load(open('/tmp/hl/codes.pkl','rb'))
code,ins=C[('M_CV_ScrapeSim','ScrapeSim2')]
lines=code.splitlines();gi=[i for i,l in enumerate(lines) if l.startswith('#define GS(')][0]
SL=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
CL=len(sys.argv)>2 and sys.argv[2]=="clamp"
NF=int(sys.argv[3]) if len(sys.argv)>3 else 40
lines[gi]='#define GS(q) (-max((q).y-600.0,0.0)*%f)'%math.tan(math.radians(SL))
code="\n".join(lines)
N=1024;W=25600.0
st=np.zeros((N,N,4),np.float32)
Tr=np.zeros((4,4),np.float32);G=np.zeros((4,4),np.float32)
V=4000.0;dt=1/30;tip=np.array([-3000.0,400.0]);ptip=tip.copy();ship=np.array([-3000.0,0.0])
roll=math.radians(40)
for f in range(NF):
    for ps in range(2):
        p=dict(DT=dt,PWX=ptip[0],PWY=ptip[1],CX=ship[0]-6400,CY=0.0,PX=ship[0]-6400,PY=0.0,UP=1.0 if ps==0 else 0.0,SX=ship[0],SY=ship[1],WX=tip[0],WY=tip[1],WD=100.0,T=f*dt,DS=0.0,DR=1.0,VX=V,VY=0.0,TH=0.0,YW=0.0,TP=0.0,WZ=-100.0,SVX=0.0,SVY=1.0,FVX=1.0,FVY=0.0,UX=0.0,UY=-math.sin(roll),UZ=math.cos(roll))
        st=hl.run(code,ins,{"P":st,"G":G,"Tr":Tr},p,uvdims=(N,N),clamp_emissive=CL).copy()
    ptip=tip.copy();ship=ship+np.array([V*dt,0]);tip=tip+np.array([V*dt,0])
    if f in (5,NF-1):print(f,'D min %.1f max %.1f | F max %.2f | B min %.3f max %.3f | cells D<-5: %d  D>5: %d  B!=0: %d'%(st[...,0].min(),st[...,0].max(),st[...,1].max(),st[...,2].min(),st[...,2].max(),(st[...,0]<-5).sum(),(st[...,0]>5).sum(),(np.abs(st[...,2])>0.01).sum()))
np.save('/tmp/hl/tcut_%s.npy'%('clamp' if CL else 'allow'),st)
tc,ti=C[('M_CV_TrackSim','TrackSim7')]
T=np.zeros((512,512,4),np.float32)
for f in range(3):
    T=hl.run(tc,ti,{"P":T,"S":st,"G":np.zeros((4,4),np.float32)},dict(SX=ship[0],SY=0.0,VX=V,VY=0.0,PSX=ship[0],PSY=0.0,PVX=V,PVY=0.0,CX=ship[0]-6400,CY=0.0,DT=1/30,SO=1.0,TO=1.0,T=f/30,DB=0.0),uvdims=(512,512)).copy()
print('track map from this fine map: slide R max %.2f cells>0.3: %d | groove G max %.2f cells>0.3: %d'%(T[...,0].max(),(T[...,0]>0.3).sum(),T[...,1].max(),(T[...,1]>0.3).sum()))
