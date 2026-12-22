import sys,numpy as np
sys.path.insert(0,'/mnt/project-files/cobra-vanguard/landscape/variants')
import variants as V
KS=['A_oasis','B_dunesea','C_gravel','D_rocks'];N=512;T=2048.0;cell=T/N
cc=-T/2+(np.arange(N)+0.5)*cell
X,YUE=np.meshgrid(cc,cc,indexing='xy');Y=-YUE
def surface_cols(k,X,Y,m):
    g=np.zeros(X.shape);w=np.zeros(X.shape)
    if k=='C_gravel':g=V.gmask(X,Y)*(1-np.clip(V.barchans(X,Y)/3,0,1))
    if k=='D_rocks':
        hm=np.zeros(X.shape)
        for mx,my,a,b,rot,hg in V.MESAS:hm=np.maximum(hm,np.exp(-(np.hypot(X-mx,Y-my)/(a*1.8))**2))
        cx,cy,L,an=V.CUESTA[0];hm=np.maximum(hm,np.exp(-(np.abs(-(X-cx)*np.sin(an)+(Y-cy)*np.cos(an))/90)**2)*(np.abs((X-cx)*np.cos(an)+(Y-cy)*np.sin(an))<L/2+80))
        g=hm*m*(0.7+0.3*V.fbm(X/50,Y/50,8));w=np.exp(-(V.wadi(X,Y)/45)**2)*m
    return np.clip(g,0,1),np.clip(w,0,1)
A=np.zeros((N,4*N,2),np.float32)
for v,k in enumerate(KS):
    m=V.edge_mask(X,Y);g,w=surface_cols(k,X,Y,m);A[:,v*N:(v+1)*N,0]=g;A[:,v*N:(v+1)*N,1]=w
    print(k,float(g.max()),float(w.max()),float(g.mean()),float(w.mean()),flush=True)
np.save('mask.npy',A)
