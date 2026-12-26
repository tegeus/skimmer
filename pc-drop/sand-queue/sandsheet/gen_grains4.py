import numpy as np,sys
from PIL import Image
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(31);S=256;img=np.zeros((512,512),np.float32)
yy,xx=np.mgrid[0:S,0:S].astype(np.float32)
for k in range(4):
    if k==2:
        lo=gaussian_filter(rng.random((S,S)),14);lo=(lo-lo.mean())/lo.std()
        d=np.sqrt(((xx-S/2)/(S*0.42))**2+((yy-S/2)/(S*0.38))**2)+0.08*lo
        den=np.clip(1-d,0,1);den=den*den*(3-2*den)
        fg=gaussian_filter(rng.random((S,S)),(0.6,2.5));fg=(fg-fg.mean())/fg.std()
        t=den*np.clip(0.9+0.1*fg,0,1)
    elif k<2:
        ang=np.arctan2(yy-S/2,(xx-S/2)*0.8);nz=1+0.10*np.sin(3*ang+k)+0.08*np.sin(7*ang+2*k)
        lo=gaussian_filter(rng.random((S,S)),10);lo=(lo-lo.mean())/lo.std()
        d=np.sqrt(((xx-S/2)/(S*0.40))**2+((yy-S/2)/(S*0.34))**2)/nz+0.10*lo
        den=np.clip(1-d,0,1)**0.8
        st=gaussian_filter(rng.random((S,S)),(0.7,7.0));st=(st-st.mean())/st.std()
        streak=np.clip(0.62+0.38*st,0,1)
        gr=(rng.random((S,S))<0.06).astype(np.float32);gr=np.clip(gaussian_filter(gr,(0.5,1.6))*5,0,1)
        loose=np.clip((0.35-den)/0.35,0,1)*np.clip(1.25-d,0,1)
        t=np.maximum(den*streak*np.clip(den*2.2,0,1),gr*loose*0.85)
    else:
        nz=gaussian_filter(rng.random((S,S)),6);nz=(nz-nz.min())/np.ptp(nz)
        g=np.exp(-(((xx-S/2)/(S*0.27))**2+((yy-S/2)/(S*0.27))**2));t=np.clip(g*(0.5+0.8*nz)-0.08,0,1)
    edge=np.clip(np.minimum(np.minimum(xx,S-1-xx),np.minimum(yy,S-1-yy))/10,0,1);t*=edge
    img[(k//2)*S:(k//2+1)*S,(k%2)*S:(k%2+1)*S]=t
Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).save(sys.argv[1])
