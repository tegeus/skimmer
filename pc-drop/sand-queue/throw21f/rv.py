import sys;sys.path.insert(0,'/tmp/t21f')
import tri21,off2,off3,offtri
V=float(sys.argv[1]);kv=eval(sys.argv[2]);pk=eval(sys.argv[3]);out=sys.argv[4]
tri21.G.PK.update(pk)
cam,look=off3.gamecam();cs,Q,pkk=tri21.run(V,cam,kv)
sh=[[4,-7,1.5],[4,7,1.5],[-8,7,1.5],[-8,-7,1.5]]
offtri.render(cs,Q,pkk,cam,look,off2.opa,off2.GS,fov=45,tag=f"{V:.0f} {kv} {pk}",ship=sh).save(out,quality=85)
