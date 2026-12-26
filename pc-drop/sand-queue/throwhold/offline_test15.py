import sys,ast,numpy as np
sys.path.insert(0,'/tmp/hl');import hl;hl.VEC.update({'U':2,'D':2,'E':2,'P':3,'CP':3,'W0':3})
src=open('/mnt/project-files/cobra-vanguard/sand/queue/sandsheet/cv_sandsheet15.py').read();t=ast.parse(src);S={}
for n in t.body:
    if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in('WPO','CARD'):S[n.targets[0].id]=ast.literal_eval(n.value)
HI=["TT","CS","LD","PS","PE","HX","HY","HZ","HD","HVX","HVY","PX","PY","PZ","PD","PVX","PVY"]
WIN=["U","D","E","P","VX","VY","WX","WY","WZ","WD","DRY"]+HI+["CP","W0"];CIN=["U","D","E","P","VX","VY","WX","WY","WZ","WD","DRY"]+HI
rng=np.random.default_rng(3);NC=600;NV=NC*4
U=np.tile(np.array([[0,0],[1,0],[1,1],[0,1]],float),(NC,1));Dd=np.repeat(rng.random((NC,2)),4,0);Ee=np.repeat(np.c_[np.zeros(NC),rng.random(NC)],4,0)
def run(seq,V,fps,flip):
    st=dict(ThrLD=-9,ThrCS=-9,ThrPS=-9,ThrPE=-9,**{f"ThrH{k}":0.0 for k in("X","Y","Z","D","VX","VY")},**{f"ThrP{k}":0.0 for k in("X","Y","Z","D","VX","VY")})
    out=[];dt=1.0/fps;T=1.0;ship=np.array([0.0,0,300])
    for i in range(int(len(seq)*0.1/dt)+int(1.0/dt)):
        tt=i*dt;k=int(tt/0.1)
        wd=0.0
        if k+1<len(seq):wd=seq[k]+(seq[k+1]-seq[k])*(tt/0.1-k)
        elif k<len(seq):wd=seq[k]
        side=-1.0 if (flip and tt>=0.6) else 1.0
        T=1.0+tt;ship=np.array([V*tt,0.0,300.0]);wing=ship+np.array([0,900*side,-450+0*wd])-np.array([0,0,0]);wz=-150.0-wd*0
        live=dict(X=wing[0],Y=wing[1],Z=wz+wd,D=wd,VX=V,VY=0.0)
        d=wd>5;start=d and (T-st["ThrLD"])>0.05
        new=dict(st);new["ThrT"]=T
        new["ThrCS"]=T if start else st["ThrCS"];new["ThrLD"]=T if d else st["ThrLD"]
        new["ThrPS"]=st["ThrCS"] if start else st["ThrPS"];new["ThrPE"]=st["ThrLD"] if start else st["ThrPE"]
        for kk in("X","Y","Z","D","VX","VY"):
            new["ThrP"+kk]=st["ThrH"+kk] if start else st["ThrP"+kk];new["ThrH"+kk]=live[kk] if d else st["ThrH"+kk]
        st=new
        prm={'VX':V,'VY':0.0,'WX':wing[0],'WY':wing[1],'WZ':wz,'WD':wd,'DRY':1.0}
        mp={"TT":"ThrT","CS":"ThrCS","LD":"ThrLD","PS":"ThrPS","PE":"ThrPE"};mp.update({"H"+k:"ThrH"+k for k in("X","Y","Z","D","VX","VY")});mp.update({"P"+k:"ThrP"+k for k in("X","Y","Z","D","VX","VY")})
        for a,b in mp.items():prm[a]=st[b]
        if abs(tt*10-round(tt*10))>1e-6 and abs(tt*20-round(tt*20))>1e-6:continue
        cam=ship+np.array([-8500,0,3000.0])
        pix={'U':U,'D':Dd,'E':Ee,'P':np.tile(ship,(NV,1)),'CP':np.tile(cam,(NV,1)),'W0':np.zeros((NV,3))}
        X=hl.run(S['WPO'],WIN,{},prm,pix=pix,npix=NV)[:,:3];A=hl.run(S['CARD'],CIN,{},prm,pix={k:pix[k] for k in('U','D','E','P')},npix=NV)[:,0]
        on=A[::4]>0.003;cx=X[::4][on]
        out.append((round(tt,3),wd,int(on.sum()),cx[:,0].mean()-ship[0] if on.any() else None,cx[:,1].mean() if on.any() else None))
    return out
for name,seq,V,flip in (("200",[0,111,300,300,251,0,0,265,234],20000.0,True),("400",[0,166,300,300,300,300,231,168,0],40000.0,False)):
    for fps in (30,60):
        print("==",name,fps)
        for r in run(seq,V,fps,flip):print(r)
