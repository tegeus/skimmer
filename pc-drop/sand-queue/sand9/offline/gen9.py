import sys;sys.path.insert(0,'/tmp/hl');import p9,p9b
s=open('/mnt/project-files/cobra-vanguard/sand/queue/slide8/cv_slide8.py').read()
head=s[:s.index('import json')].replace('SLIDE8','SAND9').replace('diag_slide8','diag_sand9')
BKV=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
SIMR=[(a,b.replace("*BK*","*%.3f*"%BKV)) for a,b in p9.R+p9b.R]
EF="(1.0-smoothstep(Wd*0.5-2500.0,Wd*0.5-300.0,max(abs(q.x-CX),abs(q.y-CY))))"
NEARR=[("c*=1.0-clamp(lap*14.0,-0.10,0.10)*(0.3+0.7*m)*inn;","c*=1.0-clamp(lap*5.0,-0.04,0.04)*(0.3+0.7*m)*wsim;"),
("c*=lerp(float3(1,1,1),float3(0.90,0.88,0.85),saturate(tk.g)*0.8*(1.0-wsim));","c*=lerp(float3(1,1,1),float3(0.84,0.80,0.75),saturate(tk.g)*(1.0-wsim));"),
("float3 c=Cb*lerp(float3(1,1,1),float3(0.95,0.93,0.91),f*dpt*0.7);","float3 c=Cb*lerp(float3(1,1,1),float3(0.84,0.80,0.75),dpt*wsim);")]
WPOR=[("float s=Texture2DSampleLevel(P,PSampler,frac(q/Wd),0).r*inn;","float s=Texture2DSampleLevel(P,PSampler,frac(q/Wd),0).r*inn*"+EF+";")]
NRMR=[("float m=smoothstep(0.0,0.45,abs(SD(q).b))*inn;","float efw="+EF+";gx*=efw;gy*=efw;float m=smoothstep(0.0,0.45,abs(SD(q).b))*inn;")]
FARR=[("return c*lerp(float3(1,1,1),float3(0.90,0.88,0.85),saturate(tk.g)*0.8);","return c*lerp(float3(1,1,1),float3(0.84,0.80,0.75),saturate(tk.g));")]
body=open('/tmp/hl/body9.txt').read()
open('/mnt/project-files/cobra-vanguard/sand/queue/sand9/cv_sand9.py','w').write(head+"SIMR="+repr(SIMR)+"\nNEARR="+repr(NEARR)+"\nWPOR="+repr(WPOR)+"\nNRMR="+repr(NRMR)+"\nFARR="+repr(FARR)+"\n"+body)
