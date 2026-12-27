import numpy as np,math
def path(V0=300.0,V1=220.0,wdeg=80.0,pre=0.6,turn=None,post=7.0,fps=60,dig=150.0,side=1):
    w=math.radians(wdeg)*side;turn=turn or math.pi/abs(w);dt=1/fps
    n=int((pre+turn+post)*fps);t=np.arange(n)*dt
    th=np.zeros(n);V=np.zeros(n);x=np.zeros((n,2));wd=np.zeros(n);om=np.zeros(n)
    h=0.0;p=np.zeros(2)
    for i,ti in enumerate(t):
        if ti<pre:v=V0;o=0.0
        elif ti<pre+turn:v=V0+(V1-V0)*(ti-pre)/turn;o=w
        else:v=V1;o=0.0
        V[i]=v;om[i]=o;th[i]=h;x[i]=p;wd[i]=dig if pre-0.3<=ti<pre+turn+0.15 else 0.0
        h+=o*dt;p=p+v*np.array([math.cos(h),math.sin(h)])*dt
    f=np.stack([np.cos(th),np.sin(th)],-1);l=np.stack([-f[:,1],f[:,0]],-1)*side
    tip=x+l*15.0
    return dict(t=t,x=x,th=th,V=V,om=om,tip=tip,wd=wd,f=f,side=side,pre=pre,turn=turn)
def bp(P,dry=1.0,A0=220.0,A1=200.0,V0=150.0,V1=150.0,DMX=0.35,TT0=100.0):
    A=np.zeros((10,4));B=np.zeros((10,4));Ee=np.zeros(10);A[:,3]=-1000;Ee[:]=-1000
    cur=9;op=0;pv=None;log=[]
    for i,t in enumerate(P["t"]):
        TT=TT0+t;v=P["V"][i]*P["f"][i]*100
        if pv is None:pv=v.copy()
        dtt=P["t"][1]-P["t"][0]
        cr=(pv[0]*v[1]-pv[1]*v[0])/max(np.dot(v,v),1.0);om=np.clip(cr/dtt,-math.radians(150),math.radians(150));pv=v.copy()
        Vm=np.linalg.norm(v);al=Vm*abs(om)
        S=np.clip((al-A0*100)/(A1*100),0,1)*np.clip((Vm-V0*100)/(V1*100),0,1)
        trig=S>0.02 and P["wd"][i]>20 and dry>0.5
        if trig:
            sd=np.sign((P["tip"][i]-P["x"][i])@np.array([-v[1],v[0]]))
            if (not op) or TT-A[cur,3]>=DMX:
                cur=(cur+1)%10;A[cur]=[P["tip"][i][0]*100,P["tip"][i][1]*100,-P["wd"][i]*0+0.0,TT];B[cur]=[v[0],v[1],om,S*sd];Ee[cur]=TT;op=1
            else:Ee[cur]=TT
        else:op=0
        log.append((t,S,cur,op))
    return A,B,Ee,log
def bp2(P,dry=1.0,DMX=0.5,TT0=100.0):
    F=["X0","Y0","X1","Y1","T0","T1","OX","OY","S","Z","K"];sl=[dict(X0=0,Y0=0,X1=0,Y1=0,T0=-1000,T1=-1000,OX=1,OY=0,S=0,Z=0,K=0) for _ in range(8)]
    cur=7;op=0;pv=None;dtt=P["t"][1]-P["t"][0];log=[]
    for i,t in enumerate(P["t"]):
        TT=TT0+t;v=P["V"][i]*P["f"][i]*100
        if pv is None:pv=v.copy()
        cr=(pv[0]*v[1]-pv[1]*v[0])/max(np.dot(v,v),1.0);om=abs(cr/dtt);pv=v.copy();Vm=np.linalg.norm(v)
        S=np.clip((Vm-15000)/20000,0,1)*np.clip((math.degrees(om)-40)/50,0,1)
        trig=S>0.02 and P["wd"][i]>20 and dry>0.5
        tip=P["tip"][i]*100
        if trig:
            o=(P["tip"][i]-P["x"][i]);o=o/np.linalg.norm(o)
            if (not op) or TT-sl[cur]["T0"]>=DMX:
                cur=(cur+1)%8;sl[cur]=dict(X0=tip[0],Y0=tip[1],X1=tip[0],Y1=tip[1],T0=TT,T1=TT,OX=o[0],OY=o[1],S=S,Z=0.0,K=0.0);op=1
            else:sl[cur].update(X1=tip[0],Y1=tip[1],T1=TT,S=max(sl[cur]["S"],S))
        else:op=0
        log.append((t,S,cur,op))
    return {f"Pl{k}_{f}":float(sl[k][f]) for k in range(8) for f in F},log
def bp3(P,dry=1.0,TT0=100.0,CH=0.5):
    F=["X0","Y0","DX","DY","VX","VY","W","T0","T1","S","Z","K"];NS=16
    sl=[dict(X0=0,Y0=0,DX=0,DY=0,VX=0,VY=0,W=0,T0=-99,T1=-99,S=0,Z=0,K=0) for _ in range(NS)]
    st=dict(cur=0,on=0,pvx=0,pvy=0,ws=0);C=None;dt=P["t"][1]-P["t"][0]
    for i,t in enumerate(P["t"]):
        T=TT0+t;vx,vy=P["V"][i]*P["f"][i]*100;sp=math.hypot(vx,vy);psp=math.hypot(st['pvx'],st['pvy'])
        W=(st['pvx']*vy-st['pvy']*vx)/max(sp*psp,1.0)/dt;W=max(-2.5,min(2.5,W));W=st['ws']+(W-st['ws'])*0.35;st['ws']=W
        wd=P["wd"][i];K=0 if dry>0.5 else 1
        S=min(max((sp-15000)/20000,0),1)*min(max((abs(W)-0.70)/0.87,0),1)*(1 if wd>20 else 0);q=S>0.05
        if C:age=T-C['T0']
        cont=C is not None and st['on']>0.5 and q and age<CH and K==C['K'] and (age<0.25 or abs(W-C['W'])<0.3*abs(C['W'])) and abs(sp-math.hypot(C['VX'],C['VY']))<0.15*math.hypot(C['VX'],C['VY'])
        tip=P["tip"][i]*100;sh=P["x"][i]*100
        if q and not cont:
            st['cur']=(st['cur']+1)%NS
            C=dict(X0=tip[0],Y0=tip[1],DX=tip[0]-sh[0],DY=tip[1]-sh[1],VX=vx,VY=vy,W=W,T0=T,T1=T,S=S,Z=0.0,K=K)
        elif q:C['T1']=T
        if C is not None:sl[st['cur']]=dict(C)
        st.update(on=1 if q else 0,pvx=vx,pvy=vy)
    prm={f"P{k}{f}":float(sl[k][f]) for k in range(NS) for f in F}
    cc=sl[st['cur']];prm.update(PCUR=float(st['cur']),PCT0=cc['T0'],PCT1=cc['T1'])
    return prm,[(k,round(s['T0']-TT0,2),round(s['T1']-TT0,2),round(s['S'],2),round(math.degrees(s['W']))) for k,s in enumerate(sl) if s['T0']>0]
