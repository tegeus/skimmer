import sys;sys.path.insert(0,'/tmp/hl');sys.path.insert(0,'/mnt/project-files/cobra-vanguard/sand/queue/sand9g/offline');import p9e,p9g
exec(open('/tmp/hl/turnbank_simr.py').read());TB=R
exec(open('/tmp/hl/bank2_simr.py').read());B2=R
FIX=[("float hcp=min(0.5*dmax,110.0);","float hcp=max(min(0.5*dmax,110.0),0.5);"),("if(h>0.0&&D>-10.0){","h=dmax>1.0?h:0.0;if(h>0.0&&D>-10.0){")]
code=open('/tmp/livez/M_CV_ScrapeSim__ScrapeSim2.hlsl').read();code="\n".join(l for l in code.splitlines() if not l.startswith('// asset'))
for RR in (p9e.R,p9g.R,TB,B2,FIX):code=p9e.ap(code,RR)
open('/tmp/lk/live.hlsl','w').write(code)
