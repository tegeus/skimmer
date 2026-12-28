import math,numpy as np,pandas as pd
F=["X0","Y0","DX","DY","VX","VY","W","T0","T1","S","Z","K"]
def replay(d,land=True,LV0=1500.0,LV1=6000.0,KL=-0.3):
    cur=0;on=0;ws=0.0;pv=None;C=dict((k,0.0) for k in F);sl=[dict((k,0.0) for k in F) for _ in range(16)]
    lsz=None;lvz=0.0;lwd=0.0;rows=[];ev=[]
    for j in range(len(d)):
        r=d.iloc[j];T=r.ThrT;dt=max(r['dt'],1e-3);vx,vy=r.VelX,r.VelY;sp=math.hypot(vx,vy)
        if pv is not None:
            Wr=(pv[0]*vy-pv[1]*vx)/max(sp*math.hypot(*pv),1)/dt;Wr=max(-5,min(5,Wr))
        else:Wr=0.0
        ws=ws+(Wr-ws)*0.35;pv=(vx,vy);wd=r.WingDig
        S=min(max((sp-15000)/20000,0),1)*min(max((abs(ws)-0.70)/0.87,0),1)*(1 if wd>20 else 0);q=S>0.05
        age=T-C['T0']
        cont=on>0.5 and q and age<0.5 and abs(0-C['K'])<0.5 and (age<0.25 or abs(ws-C['W'])<0.3*abs(C['W'])) and abs(sp-math.hypot(C['VX'],C['VY']))<0.15*math.hypot(C['VX'],C['VY'])
        op=q and not cont
        if op:cur=(cur+1)%16;C=dict(X0=r.WingX,Y0=r.WingY,DX=r.WingX-r.ActShipX,DY=r.WingY-r.ActShipY,VX=vx,VY=vy,W=ws,T0=T,T1=T,S=S,Z=r.WingZ+wd,K=0.0)
        elif q:C['T1']=T;C['S']=max(C['S'],S)
        on=1 if q else 0
        if land:
            sz=r.ShipZ;vz=0.0 if lsz is None else (sz-lsz)/dt;lsz=sz
            air=wd<=20;td=(not air) and lwd<=20
            Ls=min(max((-lvz-LV0)/(LV1-LV0),0),1)*min(max((sp-15000)/20000,0),1)
            if td and Ls>0.05:
                if on:C['K']=KL;C['S']=max(C['S'],Ls)
                else:
                    cur=(cur+1)%16;C=dict(X0=r.WingX,Y0=r.WingY,DX=r.WingX-r.ActShipX,DY=r.WingY-r.ActShipY,VX=vx,VY=vy,W=ws,T0=T,T1=T,S=Ls,Z=r.WingZ+wd,K=KL);on=1
                ev.append((round(T,2),round(-lvz/100),round(sp/100),round(Ls,2),'tag' if on and not op and C['T0']<T else 'new'))
            lvz=min(lvz,vz) if air else 0.0;lwd=wd
        sl[cur]=dict(C)
        row=dict(PlCur=cur,PlOn=on,PlC_T0=C['T0'],PlC_T1=C['T1'])
        for s in range(16):
            for k in F:row[f"Pl{s}_{k}"]=sl[s][k]
        rows.append(row)
    out=d.drop(columns=[c for c in d.columns if c.startswith('Pl')]).reset_index(drop=True)
    return pd.concat([out,pd.DataFrame(rows)],axis=1),ev
if __name__=='__main__':
    for i in (1,2,3):
        d=pd.read_csv(f'/tmp/sp4/inv{i}.csv')
        a,_=replay(d,False);b,ev=replay(d,True)
        def share(x,lg=False):
            T=x.ThrT.values;on=np.zeros(len(x),bool)
            for s in range(16):on|=(x[f'Pl{s}_T1'].values>0)&(T-x[f'Pl{s}_T1'].values<0.6)&(T-x[f'Pl{s}_T0'].values<1.2)
            return on.mean()
        lo=d.PlOn.mean()
        print(i,'logged PlOn',round(lo,2),'replica PlOn',round(a.PlOn.mean(),2),'| sand fresh (<0.6s since a slot) before',round(share(a),2),'after',round(share(b),2))
        print('  landings',ev)
        b.to_csv(f'/tmp/sp4/inv{i}_sp4.csv',index=False);a.to_csv(f'/tmp/sp4/inv{i}_sp3b.csv',index=False)
