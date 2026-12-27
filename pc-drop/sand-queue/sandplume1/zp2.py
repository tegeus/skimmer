import sys,numpy as np
sys.path.insert(0,'/tmp/sp1');import sppre as S,sandplume_hlsl as H,hl
d=S.d
for name in sys.argv[1:]:
  kv=dict(H.KV,**eval(name))
  for t in (1.34,1.54,1.85,2.05):
    i=int(np.argmin(abs(d.t.values-t)));r=d.iloc[i]
    prm=dict(SPON=1.0,SX=r.ShipX,SY=r.ShipY,T=r.ThrT,PCUR=r.PlCur,PCT0=r.PlC_T0,PCT1=r.PlC_T1,FILL=0.0)
    for s in range(16):
      for j,k in enumerate(H.F):prm[f"a{s*12+j}"]=float(r[f"Pl{s}_{k}"])
    cam=np.array([r.CamX,r.CamY,r.CamZ]);ship=np.array([r.ActShipX,r.ActShipY,r.ShipZ])
    base=dict(E=S.Eq,CP=np.tile(cam,(S.NQ,1)),W0=np.zeros((S.NQ,3)),OP=np.tile(ship,(S.NQ,1)),U=np.full((S.NQ,2),0.5,np.float32))
    run=lambda c:hl.run(H.fill(c,kv,S.SUN),H.INS,{},prm,pix=base,npix=S.NQ)[:,:3]
    P=run(H.DBG_P);I=run(H.DBG_I);v=I[:,0]>0.002
    Z=np.array([prm[f"a{s*12+10}"] for s in range(16)]);Z=np.median(Z[Z!=0])
    h=(P[v,2]-Z)/100;w=I[v,0];dx=np.hypot(P[v,0]-ship[0],P[v,1]-ship[1])/100
    print(name[:22],t,'pct',np.percentile(h,[50,90,99]).round(0),'>22m %.2f >45m %.2f'%(w[h>22.5].sum()/w.sum(),w[h>45].sum()/w.sum()),'high sand within 60m of ship %.2f'%(w[(h>22.5)&(dx<60)].sum()/max(w[h>22.5].sum(),1e-6)))
