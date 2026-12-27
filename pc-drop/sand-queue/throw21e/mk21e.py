src=open('/tmp/t21d/grains_hlsl21d.py').read()
def R(a,b):
    global src
    assert src.count(a)>0,a;src=src.replace(a,b)
R("float Dc=lerp(2500.0,9000.0,c7);","float Dc=lerp(DCLV,DCHV,c7);")
R("float al=(hz>0.5?0.10:0.62)","float al=(hz>0.5?0.10:ALGV)")
src+="\nKV.update(NGV=50000.0,DCLV=4000.0,DCHV=14000.0,FWLV=0.65,FWHV=0.65,UPLV=0.75,UPHV=0.70,ALGV=0.80,TK0V=0.45)\n"
open('/tmp/t21e/grains_hlsl21e.py','w').write(src);print('ok')
