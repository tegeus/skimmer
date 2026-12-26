import sys,math,numpy as np;sys.path.insert(0,'/tmp/hl');import hl
VAR=sys.argv[1];code=open('/tmp/lk/live.hlsl').read()
code=code.replace('1.0-smoothstep(15000.0,17000.0,max(rs.x,rs.y))','1.0')
CX,CY=0.0,0.0;X0=-3000.0;SL=0.03
L=code.splitlines();gi=[i for i,l in enumerate(L) if l.startswith('#define GS(')][0];L[gi]=f'#define GS(q) (-820.0+{SL}*((q).x-({X0})))';code="\n".join(L)
if VAR=='fix':
    a="D=min(D,Dc);";assert code.count(a)==1
    code=code.replace(a,"float lw=max(GS(q)+805.0,0.0);if(Dc<0.0){float dcut=-Dc;float hk=max(40.0-abs(dcut-lw),0.0)/40.0;Dc=-max(min(dcut,lw)-hk*hk*10.0,0.0);}D=min(D,Dc);")
    a="if(D>-10.0)D=max(D,Db);";assert code.count(a)==1
    code=code.replace(a,a+"D=max(D,-lw);")
ins=['DT','PWX','PWY','UV','P','G','Tr','CX','CY','PX','PY','UP','SX','SY','WX','WY','WD','T','DS','DR','VX','VY','TH','YW','TP','WZ','SVX','SVY','FVX','FVY','UX','UY','UZ']
N=1024;st=np.zeros((N,N,4),np.float32);Z=np.zeros((4,4),np.float32)
V=-20000.0;dt=1/30;x=9000.0;y=-900.0;pw=(x,y+900)
UZ=0.75;uh=math.sqrt(1-UZ*UZ)
for f in range(int(15000/abs(V)/dt)):
    t=f*dt;xn=x+V*dt;wx,wy=xn,y+900.0;g=-820.0+SL*(wx-X0);WD=150.0
    for ps in range(2):
        p=dict(DT=dt,PWX=pw[0],PWY=pw[1],CX=CX,CY=CY,PX=CX,PY=CY,UP=1.0 if ps==0 else 0.0,SX=xn,SY=y,WX=wx,WY=wy,WD=WD,T=t,DS=0.0,DR=1.0,VX=V,VY=0.0,TH=1.0,YW=180.0,TP=0.0,WZ=g-WD,SVX=0.0,SVY=1.0,FVX=-1.0,FVY=0.0,UX=0.0,UY=-uh,UZ=UZ)
        st=hl.run(code,ins,{"P":st,"G":Z,"Tr":Z},p,uvdims=(N,N)).copy()
    x=xn;pw=(wx,wy)
np.save(f'/tmp/wl/D_{VAR}.npy',st[...,0]);print(VAR,np.nanmin(st[...,0]),np.nanmax(st[...,0]))
