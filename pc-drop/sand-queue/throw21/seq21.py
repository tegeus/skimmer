import sys;sys.path.insert(0,'/tmp/g21');import off2,numpy as np
from PIL import Image
V=float(sys.argv[1]);fr=[]
cam,look=off2.VIEWS['chase']
for k in range(6):
    cs,Q,pk=off2.run(V,cam,TT=100.0+k/60,dig=1.5+k/60,kv=dict(NGV=80000.0))
    fr.append(off2.render(cs,Q,pk,cam,look,tag=f"frame {k}").crop((380,180,960,540)))
w,h=fr[0].size;s=Image.new('RGB',(w*3,h*2));[s.paste(f,((i%3)*w,(i//3)*h)) for i,f in enumerate(fr)];s.save(f'/tmp/g21/seq{int(V)}.jpg',quality=85)
fr[0].save(f'/tmp/g21/seq{int(V)}.gif',save_all=True,append_images=fr[1:],duration=60,loop=0)
