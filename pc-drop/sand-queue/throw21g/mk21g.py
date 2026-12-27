src=open('/tmp/t21f/grains_hlsl21f.py').read()
def R(a,b):
    global src
    assert src.count(a)>0,a;src=src.replace(a,b)
R("float3 sp=seg-dv*dot(seg,dv);float Lp=length(sp);","float3 sp=seg-dv*dot(seg,dv);float Lp=length(sp)*(0.55+0.9*frac(h5*7.31));")
R("float3 ay=normalize(cross(ax,dv));","float3 ay=normalize(cross(ax,dv));ax=normalize(ax+ay*(frac(h6*5.3)-0.5)*SJV);ay=normalize(cross(ax,dv));")
src+="\nKV.update(SJV=0.6)\n"
open('/tmp/t21g/grains_hlsl21g.py','w').write(src);print('ok')
