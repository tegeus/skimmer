import sys,re
sys.path.insert(0,'/tmp/hl');import mockue as M
Q='/mnt/project-files/cobra-vanguard/sand/queue/'
s5=open(Q+'slide5/cv_slide5.py').read()
i=s5.index('TINT0=r"""');j=s5.index('import json',i);g={};exec(s5[i:j],g)
tint5=g['TINT0']+g['TDBG']+"return oc;";nrm5=g['NRM5']
NEED=["DT","PWX","PWY","UV","P","G","Tr","CX","CY","PX","PY","UP","SX","SY","WX","WY","WD","T","DS","DR","VX","VY","TH","YW","TP","WZ","SVX","SVY","FVX","FVY","UX","UY","UZ"]
GS="#define GS(q) Texture2DSampleLevel(G,GSampler,frac(float2((q).x/204800.0+0.5,-(q).y/204800.0+0.5))+0.00048828125,0).r"
NM,SM,S2=M.setup(GS,tint5,nrm5,NEED)
for script in sys.argv[1:]:
    G={'__name__':'__main__','STEP':'apply'}
    try:exec(compile(open(script).read(),script,'exec'),G)
    except SystemExit:pass
print("\n".join(open('/tmp/hl/proj/Scripts/claude/'+[f for f in __import__('os').listdir('/tmp/hl/proj/Scripts/claude') if f.startswith('diag_')][-1]).read().splitlines()[-25:]))
TM=M.ASSETS.get('/Game/CobraVanguard/Materials/M_CV_TrackSim');CM=M.ASSETS.get('/Game/CobraVanguard/Materials/M_CV_TrackCopy')
rep=[]
for m in (NM,SM,S2,TM,CM):
    if m is not None:rep+=M.wiring_report(m)
print("WIRING:");print("\n".join(rep) or "all declared inputs connected and used")
import pickle
codes={}
for m in (NM,SM,S2,TM,CM):
    if m is None:continue
    for e in M.customs(m):codes[(m.nm,e.get_editor_property('description'))]=(str(e.get_editor_property('code')),[str(c.get_editor_property('input_name')) for c in e.get_editor_property('inputs')])
pickle.dump(codes,open('/tmp/hl/codes.pkl','wb'))
for nm in ('MI_CV_TrackA','MI_CV_TrackB'):
    mi=M.ASSETS.get('/Game/CobraVanguard/Materials/'+nm);print(nm,'parent',getattr(mi.p.get('parent'),'nm',None),mi.p.get('sc'),{k:v.get_name() for k,v in mi.p.get('tx',{}).items()}) if mi else print(nm,'missing')
