src=open('/tmp/t21g/grains_hlsl21g.py').read()
def R(a,b):
    global src
    assert src.count(a)>0,a;src=src.replace(a,b)
a="al*=saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV);"
R(a,"al*=lerp(1.0,saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV),saturate((25000.0-length(P-CP))/10000.0));al*=lerp(1.0,saturate((pg.z-zg-GF0V)/GF1V),saturate((tg-0.25)/0.15));al*=saturate((AGXV-ac)/0.2);")
src+="\nKV.update(AGXV=9.0,GF0V=30.0,GF1V=120.0,NCK0V=0.55)\n"
open('/tmp/t21h/grains_hlsl21h.py','w').write(src);print('ok')
