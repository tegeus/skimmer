import sys,os;sys.path.insert(0,'/tmp/p23')
mod=sys.argv[1];sys.path.insert(0,os.path.dirname(mod))
import importlib,poff,turn,numpy as np
G=importlib.import_module(os.path.basename(mod)[:-3]);poff.G=G
kv=eval(sys.argv[2]);pk=eval(sys.argv[3]);V0=float(sys.argv[4]);out=sys.argv[5]
G.PK.update(pk)
P=turn.path(V0=V0,V1=V0*0.73,wdeg=80);prm,info=turn.bp3(P)
poff.frame(P,prm,P["pre"]+4.0,"back",kv).save(out,quality=85)
