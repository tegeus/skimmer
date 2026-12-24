import sys,numpy as np
for f in sys.argv[1:]:
    d=np.load(f);D,qx,qy,tx,ty=d['D'],d['qx'],d['qy'],d['tx'],d['ty']
    xs=np.interp(np.linspace(0,len(tx)-1,400),np.arange(len(tx)),tx);ys=np.interp(np.linspace(0,len(ty)-1,400),np.arange(len(ty)),ty)
    X0=qx[0];Y0=qy[:,0]
    def at(x,y):
        j=np.argmin(np.abs(X0-x));i=np.argmin(np.abs(Y0-y));return D[i,j]
    W=[];B=[]
    for k in range(5,395):
        dx,dy=xs[k+5]-xs[k-5],ys[k+5]-ys[k-5];L=np.hypot(dx,dy);nx,ny=-dy/L,dx/L
        prof=np.array([at(xs[k]+nx*o,ys[k]+ny*o) for o in np.arange(-1500,1501,25)])
        W.append((prof<-20).sum()*0.25);B.append(prof.max())
    W=np.array(W);B=np.array(B)
    print(f,'width m:',' '.join('%.1f'%w for w in W[::13]));print('   berm cm:',' '.join('%.0f'%b for b in B[::13]))
    print('   width step rms %.2f m, berm step rms %.1f cm'%(np.diff(W).std(),np.diff(B).std()))
