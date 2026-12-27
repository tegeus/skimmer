import numpy as np,sys,math
sys.path.insert(0,'/tmp/g21b')
import off2 as O
from PIL import Image,ImageDraw,ImageFilter
def gamecam(dist=90.0,elev=18.0,pitch=23.8,lat=0.0):
    e=math.radians(elev);cam=np.array([-dist*math.cos(e),lat,1.5+dist*math.sin(e)])
    p=math.radians(pitch);look=cam+np.array([math.cos(p),0,-math.sin(p)])*100
    return cam,look
def mblur(img,cam,look,V,dt,W=960,H=540,fov=45,ns=12):
    cam=np.array(cam,float);fwd=np.array(look)-cam;fwd/=np.linalg.norm(fwd);rt=np.cross(fwd,[0,0,1]);rt/=np.linalg.norm(rt);up=np.cross(rt,fwd);tf=np.tan(np.radians(fov))
    yy,xx=np.mgrid[0:H,0:W];dx=(xx-W/2)/(W/2)*tf;dy=-(yy-H/2)/(W/2)*tf
    ray=fwd+dx[...,None]*rt+dy[...,None]*up;tg=-cam[2]/np.minimum(ray[...,2],-1e-4);gp=cam+ray*np.where(ray[...,2]<0,tg,1e5)[...,None]
    q=gp-np.array([V*dt,0,0]);v=q-cam;z=v@fwd
    sx=W/2+(v@rt)/z/tf*W/2-xx;sy=H/2-(v@up)/z/tf*W/2-yy
    m=np.hypot(sx,sy);cap=0.05*W;k=np.minimum(1,cap/np.maximum(m,1e-6));sx*=k;sy*=k
    a=np.asarray(img).astype(np.float32);out=np.zeros_like(a)
    for i in range(ns):
        t=(i+0.5)/ns-0.5
        X=np.clip((xx+sx*t).round().astype(int),0,W-1);Y=np.clip((yy+sy*t).round().astype(int),0,H-1)
        out+=a[Y,X]
    return Image.fromarray((out/ns).astype(np.uint8)),float(np.median(m[H//2:]))
if __name__=="__main__":
    V=float(sys.argv[1]);out=sys.argv[2];kv=eval(sys.argv[3]) if len(sys.argv)>3 else None
    cam,look=gamecam()
    cs,Q,pk=O.run(V,cam,kv=kv)
    im=O.render(cs,Q,pk,cam,look,fov=45,tag=f"{V:.0f} m/s game cam, sharp")
    ims=[im]
    for fps in (60,30):
        b,mm=mblur(im,cam,look,V,0.2/fps);d=ImageDraw.Draw(b);d.rectangle((0,0,500,20),fill=(0,0,0));d.text((6,6),f"{V:.0f} m/s game cam, blur 0.2 at {fps} fps (ground ~{mm:.0f}px)",fill=(255,255,0));ims.append(b)
    s=Image.new('RGB',(960,540*3))
    for i,x in enumerate(ims):s.paste(x,(0,540*i))
    s.save(out,quality=85)
