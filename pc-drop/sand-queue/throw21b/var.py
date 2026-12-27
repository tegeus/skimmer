import sys;sys.path.insert(0,'/tmp/g21b')
import off2 as O,off3 as P
V=float(sys.argv[1]);kv=eval(sys.argv[2]);out=sys.argv[3];tag=sys.argv[4]
cam,look=P.gamecam()
cs,Q,pk=O.run(V,cam,kv=kv)
O.render(cs,Q,pk,cam,look,fov=45,tag=f"{V:.0f} m/s {tag}").save(out,quality=85)
