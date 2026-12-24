import numpy as np,math
N=512;W=102400.0;cell=W/N
def TC(S,V):
    v=np.array(V,float);l=np.linalg.norm(v)
    d=v/l if l>1e-3 else np.array([1.0,0.0])
    return np.array(S,float)-d*25000.0*min(l/10000.0,1.0)
def fr(x):return x-np.floor(x)
uv=(np.indices((N,N))[::-1].transpose(1,2,0)+0.5)/N  # [...,0]=u(x),[...,1]=v(y)
def step(T,S,V,PS,PV,fine,dt,tsec,wetfn):
    C=TC(S,V);Pc=TC(PS,PV);base=C-W/2;bp=Pc-W/2
    q=base+fr((uv*W-base)/W)*W
    inP=np.all((q>=bp)&(q<bp+W),axis=2)
    T0=np.where(inP[...,None],T,0.0)
    r,g=fine(q)
    hq=fr(np.sin((q[...,0]+np.floor(tsec*60)*1.37)*12.9898+q[...,1]*78.233)*43758.5453)
    hq2=fr(np.sin((q[...,0]*1.7+np.floor(tsec*60)*0.91)*39.3468+q[...,1]*11.135)*43758.5453)
    dt=min(max(dt,0.004),0.08)
    R=np.maximum(T0[...,0]-np.where(hq<dt*12.5,0.004,0),r);G=np.maximum(T0[...,1]-np.where(hq2<dt*6.25,0.004,0),g)
    wet=wetfn(q);return np.dstack([R*(1-wet),G*(1-wet)])
def sample(T,S,V,p):
    C=TC(S,V);b=C-W/2
    if not np.all((p>=b+400)&(p<b+W-400)):return 0.0,0.0
    u=fr(np.array(p)/W)*N-0.5;i,j=int(round(u[1]))%N,int(round(u[0]))%N;return T[i,j]
def scenario(speed,fps,dur=25,water=False,wrap_at=None):
    dt=1.0/fps;T=np.zeros((N,N,2));S=np.array([0.0,0.0]);V=np.array([speed,0.0]);PS=S.copy();PV=V.copy()
    spot=np.array([3000.0,0.0])  # slid patch 30 m ahead of start
    tslide=spot[0]/speed if speed>0 else 0.0
    def fine(q):
        # fine sim content: slid memory 1 at spot (6x6 m patch) while within 150 m of ship and fine window; groove line along y=0 from x=0..spot
        d=np.abs(q-S);inwin=(np.maximum(d[...,0],d[...,1])<15000)
        t=tnow-tslide
        patch=(np.abs(q[...,0]-spot[0])<300)&(np.abs(q[...,1]-1500)<300)
        r=np.where(patch&inwin&(t>=0),max(0.0,1.0-max(t,0)/20.0),0.0)
        groove=(np.abs(q[...,1]-600)<150)&(q[...,0]<S[0])&(q[...,0]>-1e9)&inwin
        g=np.where(groove,0.8,0.0);return r,g
    wetfn=(lambda q:((q[...,0]>12000)&(q[...,0]<14000)).astype(float)) if water else (lambda q:np.zeros(q.shape[:2]))
    log=[];tnow=0.0
    for k in range(int(dur*fps)):
        tnow=k*dt
        if wrap_at and abs(tnow-wrap_at)<dt/2:S=S+np.array([1024000.0,0.0])
        T=step(T,S,V,PS,PV,fine,dt,tnow,wetfn)
        PS=S.copy();PV=V.copy();S=S+V*dt
        if k%int(fps/2)==0:
            sp=spot+ (np.array([1024000.0,0]) if (wrap_at and tnow>wrap_at) else 0)
            r,_=sample(T,S,V,spot+np.array([0,1500.0]));_,g=sample(T,S,V,np.array([max(S[0]-20000,100.0),600.0]))
            log.append((round(tnow,1),round((S[0]-spot[0])/100,0),round(float(r),2),round(float(g),2)))
    return log
for sp,fps,lab in ((1000,30,'slow 10 m/s 30fps'),(1000,60,'slow 10 m/s 60fps'),(30000,30,'fast 300 m/s 30fps')):
    L=scenario(sp,fps)
    print(lab);print('  t s, ship past spot m, slide tone at spot, groove tone 200 m behind ship')
    print('  '+' | '.join(f"{a}s {b}m R{c} G{d}" for a,b,c,d in L[::4]))
import types
def wcheck(water):
    T=np.zeros((N,N,2));S=np.array([0.0,0.0]);V=np.array([1000.0,0.0]);PS=S.copy();PV=V.copy();out=[]
    def fine(q):
        d=np.abs(q-S);inwin=np.maximum(d[...,0],d[...,1])<15000
        return np.zeros(q.shape[:2]),np.where((np.abs(q[...,1]-600)<150)&(q[...,0]<S[0])&inwin,0.8,0.0)
    wetfn=(lambda q:((q[...,0]>12000)&(q[...,0]<14000)).astype(float)) if water else (lambda q:np.zeros(q.shape[:2]))
    for k in range(int(20*30)):
        T=step(T,S,V,PS,PV,fine,1/30,k/30,wetfn);PS=S.copy();PV=V.copy();S=S+V/30
    return [round(float(sample(T,S,V,np.array([x,600.0]))[1]),2) for x in (10000,13000,16000)]
print('groove tone at x=100/130/160 m after 20 s, dry:',wcheck(False),' with water at 120-140 m:',wcheck(True))
L=scenario(1000,30,wrap_at=5.0);print('map wrap at 5 s: slide tone',[(a,c) for a,b,c,d in L if 4<=a<=7])
