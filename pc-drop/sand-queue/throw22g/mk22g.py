src=open('/tmp/p22f/plume_hlsl22f.py').read()
a="al*=saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV);"
assert src.count(a)>0
src=src.replace(a,"al*=lerp(1.0,saturate((length(pg-CP)/max(length(P-CP),100.0)-NCK0V)/NCKWV),saturate((25000.0-length(P-CP))/10000.0));")
open('/tmp/p22g/plume_hlsl22g.py','w').write(src);print('ok')
