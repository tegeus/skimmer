import sys,csv,numpy as np
exec(open('/tmp/t16/rep.py').read().split("rows=list")[0].replace("sys.argv[2] if len(sys.argv)>2 else 'cv_sandsheet15.py'","'cv_sandsheet16.py'"))
rows=list(csv.DictReader(open('/mnt/project-files/throw14c_frames_%s.csv'%sys.argv[1])))
st={k:0.0 for k in ["LD","CS","PS","PE","HX","HY","HZ","HD","HVX","HVY","PX","PY","PZ","PD","PVX","PVY"]}
st.update(LD=-9,CS=-9,PS=-9,PE=-9)
for r in rows:
    g=lambda k:float(r[k]);T=g('gametime');WD=g('WingDig')
    d=WD>5;stt=d and T-st['LD']>0.05
    sc=lambda D,S,E:min(max((D-5)/40,0),1)*max(0,min(E+0.06,T)-max(S,T-0.3));sH=sc(st['HD'],st['CS'],st['LD']);sP=sc(st['PD'],st['PS'],st['PE']);cp=stt and sH>=sP
    n=dict(st)
    if cp:
        for k in("X","Y","Z","D","VX","VY"):n['P'+k]=st['H'+k]
        n['PS']=st['CS'];n['PE']=st['LD']
    if stt:n['CS']=T
    if d:
        n['LD']=T;n['HX']=g('WingX');n['HY']=g('WingY');n['HZ']=g('WingZ')+WD;n['HVX']=g('mpcShipVX');n['HVY']=g('mpcShipVY')
        n['HD']=WD if stt else max(WD,st['HD'])
    st=n
    ship=np.array([g('shipx'),g('shipy'),g('shipz')]);v=np.array([g('shipvx'),g('shipvy')]);f=v/max(np.linalg.norm(v),1)
    cam=ship+np.r_[-f*8500,3000.0]
    prm={'VX':g('mpcShipVX'),'VY':g('mpcShipVY'),'WX':g('WingX'),'WY':g('WingY'),'WZ':g('WingZ'),'WD':WD,'DRY':1.0,'T':T,'TT':T}
    for k in HI[1:]:prm[k]=st[k]
    pix={'U':U,'D':Dd,'E':Ee,'P':np.tile(ship,(NV,1)),'CP':np.tile(cam,(NV,1)),'W0':np.zeros((NV,3))}
    res=[]
    for S,ins in ((B,base+["T"]),(C,base+HI)):
        X=hl.run(S['WPO'],ins+["CP","W0"],{},prm,pix=pix,npix=NV)[:,:3];A=hl.run(S['CARD'],ins,{},prm,pix={k:pix[k] for k in('U','D','E','P')},npix=NV)[:,0]
        on=A[::4]>0.003;c=X[::4][on];w=np.array([g('WingX'),g('WingY')])
        if on.any():
            al=(c[:,:2]-w)@f;sd=(c[:,:2]-w)@np.array([-f[1],f[0]]);res.append(f"{on.sum():4d} fr{al.max()/100:6.1f} p90 {np.percentile(al,90)/100:6.1f} side{np.median(sd)/100:6.1f} op{A[::4][on].sum():5.0f}")
        else:res.append("   0"+" "*36)
    print(r['t'],r['WingDig'][:5].rjust(5),'|14b',res[0],'|16',res[1])
