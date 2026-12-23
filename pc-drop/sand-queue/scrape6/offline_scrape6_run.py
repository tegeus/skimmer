exec(open("/tmp/rp/s6.py").read())
P0=[pose(t) for t in np.arange(0.3,1.55,0.05)];xs=[p['A'][0] for p in P0];ys=[p['A'][1] for p in P0]
box=(min(xs)-1500,max(xs)+1500,min(ys)-1500,max(ys)+1500)
ims=[]
for fps in (30,60):
    D=run6((0.3,1.55),fps,lambda t,P:60.0,box=box);D=relax2(D,n=150)
    g=(np.clip(128+D*0.8,0,255)).astype(np.uint8)[::-1];im=Image.fromarray(g).convert('RGB');im=im.resize((im.width//2,im.height//2))
    ImageDraw.Draw(im).text((6,6),f"scrape6 {fps} fps, 60 cm contact, tip velocity",fill=(255,0,0));ims.append(im)
S=Image.new('RGB',(sum(i.width for i in ims)+10,ims[0].height),(255,255,255));x=0
for i in ims:S.paste(i,(x,0));x+=i.width+10
S.save('/tmp/rp/s6_replay.png')
# constant banks straight
def Pc(r,V,slip):
    y=math.radians(90);F=np.array([math.cos(y),math.sin(y)]);S=np.array([F[1],-F[0]]);ar=math.radians(r)
    U=np.array([S[0]*math.sin(ar),S[1]*math.sin(ar),math.cos(ar)]);sl=math.radians(90+slip)
    return dict(A=np.array([0.0,0.0]),WZ=0,S=S,F=F,U=U,v=V*np.array([math.cos(sl),math.sin(sl)]),r=r)
cs=25.0;W,H=900,110;rows=[]
for r in (15,30,48):
    for WD in (40,120):
        gx=np.arange(-5000,5000,cs);gy=np.arange(-6000,1500,cs);qx,qy=np.meshgrid(gx,gy);D=np.zeros_like(qx)
        for k in range(21):
            P=Pc(r,8000,-40);P['A']=P['v']*(k/30.0-0.7)
            c=cut6(qx,qy,P,WD);cut,berm=c;D=np.minimum(D,np.where(cut<-1,cut,D));D=np.where((berm>0)&(D>-10)&(cut>=-1),np.maximum(D,berm),D)
        D2=relax2(D.copy(),n=200)
        # cross-section perpendicular to travel through point -1500 along v
        vdir=P['v']/np.linalg.norm(P['v']);pr=np.array([-vdir[1],vdir[0]]);c0=-0.35*P['v']
        ls=np.arange(-1200,1200,cs);pts=c0[None,:]+ls[:,None]*pr[None,:]
        ix=np.clip(((pts[:,0]+5000)/cs).astype(int),0,len(gx)-1);iy=np.clip(((pts[:,1]+6000)/cs).astype(int),0,len(gy)-1)
        prof=D2[iy,ix];w=(prof<-10).sum()*cs/100;rows.append((r,WD,ls,D[iy,ix],prof))
        print(f"bank {r} contact {WD}: depth {-prof.min():.0f} cm width {w:.1f} m berm {prof.max():.0f} cm")
im=Image.new('RGB',(W,H*len(rows)),(255,255,255));d=ImageDraw.Draw(im)
for i,(r,WD,ls,a,b) in enumerate(rows):
    oy=i*H+40;sc=W/len(ls);d.line([(0,oy),(W,oy)],fill=(210,210,210))
    for arr,col in ((a,(160,160,160)),(b,(180,90,20))):d.line([(k*sc,oy-arr[k]*0.2) for k in range(len(ls))],fill=col,width=2)
    d.text((5,oy+45),f"bank {r} deg, wing {WD} cm into sand: grey = cut, brown = after slump",fill=(0,0,0))
im.save('/tmp/rp/s6_banks.png')
