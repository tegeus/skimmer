import numpy as np,sys
N=160;cs=25.0
y,x=np.mgrid[0:N,0:N]*cs;x=x-N*cs/2;y=y-N*cs/2
def run(new,passes,p=100.0,V=0.0):
    D=np.zeros((N,N));sl=(0.35+0.65*np.clip((V-150)/650,0,1)) if new else 1.0
    hw=np.clip(40+p*1.2,60,300);bw=hw*1.3;dp=0.6*p*sl;Lw=max(V*0.09,30)
    dirx,diry=1.0,0.0
    t=np.clip(x*dirx+y*diry,-Lw,0);cx=t*dirx;cy=t*diry;d=np.hypot(x-cx,y-cy)+1e-6
    ss=lambda e0,e1,v:(lambda u:u*u*(3-2*u))(np.clip((v-e0)/(e1-e0),0,1))
    inner=d<hw;ring=(d>=hw)&(d<hw+bw)
    tg=-dp*ss(hw,hw*0.45,d)
    qix=cx+(x-cx)*(hw*0.5/d);qiy=cy+(y-cy)*(hw*0.5/d)
    ii=np.clip(np.round(qiy/cs+N/2).astype(int),0,N-1);jj=np.clip(np.round(qix/cs+N/2).astype(int),0,N-1)
    ti=-dp*ss(hw,hw*0.45,hw*0.5)
    bump=np.clip(1-np.abs(d-hw-bw*0.45)/(bw*0.55),0,1);bump=bump*bump*(3-2*bump)
    wt=ss(-Lw,-Lw+bw,x*dirx+y*diry)
    Ai=2*hw*Lw+np.pi*hw*hw;Aw=(2*Lw+np.pi*(hw+0.45*bw))*0.55*bw
    rng=np.random.default_rng(1)
    for k in range(passes):
        Dp=D.copy()
        ri=np.maximum(0,Dp[ii,jj]-ti)
        Dn=Dp.copy()
        m=inner&(Dn>tg);Dn[m]=tg[m]
        if new:
            ad=ri*bump*wt*0.75*Ai/Aw
            cap=0.4*dp*bump
            Dn=np.where(ring&(ad>0),np.maximum(Dn,np.minimum(Dn+ad,cap)),Dn)
        else:
            Dn=np.where(ring,Dn+ri*bump*wt,Dn)
        h0=Dp;T0=0.7*cs;oS=np.zeros_like(D);iS=np.zeros_like(D)
        for sh in ((0,1),(0,-1),(1,0),(-1,0)):
            hn=np.roll(Dp,sh,(0,1));kk=0.2*(0.35+0.65*rng.random(D.shape))
            oS+=kk*np.maximum(0,(h0-hn)-T0);iS+=kk*np.maximum(0,(hn-h0)-T0)
        D=np.clip(Dn-oS+iS,-200,120) if new else np.clip(Dn-oS+iS,-250,250)
    return D
for new in (False,True):
    for n in (600,3000,7200):
        D=run(new,n);print('new' if new else 'old',n,'max %.1f min %.1f mass %.0f'%(D.max(),D.min(),D.sum()*cs*cs/1e6))
