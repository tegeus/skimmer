import sys,csv,math,numpy as np;sys.path.insert(0,'/tmp/hl');sys.path.insert(0,'/mnt/project-files/cobra-vanguard/sand/queue/sand9g/offline');import hl,p9e,p9g
exec(open('/tmp/hl/turnbank_simr.py').read());TB=R
exec(open('/tmp/hl/bank2_simr.py').read());B2=R
FIX=[("float hcp=min(0.5*dmax,110.0);","float hcp=max(min(0.5*dmax,110.0),0.5);"),
("if(h>0.0&&D>-10.0){","h=dmax>1.0?h:0.0;if(h>0.0&&D>-10.0){")]
T0,T1,VAR=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
rows=[{k:float(v) for k,v in r.items()} for r in csv.DictReader(open('/mnt/project-files/sandpath_S300_60.csv'))]
code=open('/tmp/livez/M_CV_ScrapeSim__ScrapeSim2.hlsl').read();code="\n".join(l for l in code.splitlines() if not l.startswith('// asset'))
for RR in (p9e.R,p9g.R,TB,B2):code=p9e.ap(code,RR)
if VAR=='fix':code=p9e.ap(code,FIX)
code=code.replace('1.0-smoothstep(15000.0,17000.0,max(rs.x,rs.y))','1.0')
ins=['DT','PWX','PWY','UV','P','G','Tr','CX','CY','PX','PY','UP','SX','SY','WX','WY','WD','T','DS','DR','VX','VY','TH','YW','TP','WZ','SVX','SVY','FVX','FVY','UX','UY','UZ']
sec=[r for r in rows if T0<=r['t']<=T1];CX=np.mean([r['WingX'] for r in sec]);CY=np.mean([r['WingY'] for r in sec])
L=code.splitlines();gi=[i for i,l in enumerate(L) if l.startswith('#define GS(')][0];L[gi]='#define GS(q) 0.0';code="\n".join(L)
N=1024;Wd=25600.0;st=np.zeros((N,N,4),np.float32);Z=np.zeros((4,4),np.float32)
for r in sec:
    sv=np.array([r['WingX']-r['ShipX'],r['WingY']-r['ShipY']]);sv/=np.linalg.norm(sv);vv=np.array([r['ShipVX'],r['ShipVY']]);fv=vv/np.linalg.norm(vv)
    uh=math.sqrt(max(0,1-r['WingUZ']**2))
    for ps in range(2):
        p=dict(DT=r['SimDT'],PWX=r['WingPX'],PWY=r['WingPY'],CX=CX,CY=CY,PX=CX,PY=CY,UP=1.0 if ps==0 else 0.0,SX=r['ShipX'],SY=r['ShipY'],WX=r['WingX'],WY=r['WingY'],WD=r['WingDig'],T=r['t'],DS=0.0,DR=1.0,VX=r['ShipVX'],VY=r['ShipVY'],TH=1.0,YW=math.degrees(math.atan2(fv[1],fv[0])),TP=0.0,WZ=r['WingZ'],SVX=sv[0],SVY=sv[1],FVX=fv[0],FVY=fv[1],UX=-sv[0]*uh,UY=-sv[1]*uh,UZ=r['WingUZ'])
        st=hl.run(code,ins,{"P":st,"G":Z,"Tr":Z},p,uvdims=(N,N)).copy()
D=st[...,0];print(VAR,'max',np.nanmax(D),'min',np.nanmin(D),'nan',np.isnan(D).sum(),'cells>100',(D>100).sum(),'cut vol',-D[D<0].sum(),'bank vol',D[D>0].sum())
np.save(f'/tmp/bar/D_{VAR}_{T0}.npy',D)
