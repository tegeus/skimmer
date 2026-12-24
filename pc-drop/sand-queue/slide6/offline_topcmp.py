exec(open('/tmp/s5/run6.py').read().split('if __name__')[0])
from PIL import Image,ImageDraw
import sys
ims=[]
for e8 in (False,True):
    r=run(30,e8,times=(0,1,3))
    for t in (1,3):
        dd=r['out'][t][0]-r['out'][0][0];g=np.clip(128+dd*3,0,255).astype(np.uint8)
        im=Image.fromarray(g).resize((176*3,150*3),Image.NEAREST);ImageDraw.Draw(im).text((4,4),f"{'8dir' if e8 else '4dir'} t={t}s height change",fill=255);ims.append(im)
S=Image.new('L',(528*2,450*2))
for k,im in enumerate(ims):S.paste(im,((k%2)*528,(k//2)*450))
S.save('topcmp.png')
