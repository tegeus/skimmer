import sys,re
sys.path.insert(0,'/tmp/t21f')
import grains_hlsl21f as G
s=open('/tmp/t21b/cv_sandgrains21.py').read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:60],s.count(a));s=s.replace(a,b)
rep('"diag_sandgrains.txt"','"diag_sandgrains21f.txt"')
rep('"Scripts","claude","throw21")','"Scripts","claude","throw21f")')
lines=s.split('\n')
for i,l in enumerate(lines):
    if l.startswith('COMMON='):lines[i]='COMMON=""'
    elif l.startswith('WPO='):lines[i]='WPO='+repr(G.UE_WPO)
    elif l.startswith('INFO='):lines[i]='INFO='+repr(G.UE_INFO)+'\nFLIGHT='+repr(G.UE_FLIGHT)
    elif l.startswith('OPA='):lines[i]='OPA='+repr(G.OPA)
    elif l.startswith('PK={'):lines[i]='PK='+repr(dict(G.PK))
    elif l.startswith('KV={'):lines[i]='KV='+repr(dict(G.KV))
s='\n'.join(lines)
rep("'PVX', 'PVY']\nc_w","'PVX', 'PVY','QW']\nc_w") if False else None
rep('LG=float(globals().get("LG",1.0));PREX=globals().get("PREX",True)',
'''LG=float(globals().get("LG",1.0));PREX=globals().get("PREX",True);MERGE=globals().get("MERGE",True);TPASS=globals().get("TPASS","before")
KBR=float(globals().get("KBR",1.0));KBU=float(globals().get("KBU",0.8));KBF=float(globals().get("KBF",1.0))
BOOST=all(n in names for n in ("PlC_S","PlC_K","PlC_T1")) and globals().get("BOOST",True)
log(f"boost {'on' if BOOST else 'off (plpool values not in MPC)'} KBR {KBR} KBU {KBU} KBF {KBF} merge {MERGE} tpass {TPASS}")
def addboost(c):
    if not BOOST:return c
    kb="float kb=saturate(QS)*(1.0-step(0.5,QK))*saturate(1.0-(TT-QT1)/%.4f);"%KBF
    a="float c3=";assert c.count(a)==1;c=c.replace(a,kb+"\\n"+a)
    b="if(c3>saturate(I*RKV)";assert c.count(b)==1;c=c.replace(b,"if(c3>saturate((1.0+%.4f*kb)*I*RKV)"%KBR)
    c2,n=re.subn(r"float upk=lerp\\(([^;]*)\\);",lambda m:"float upk=lerp(%s)*(1.0+%.4f*kb);"%(m.group(1),KBU),c);assert n==1
    return c2
import re''')
rep('for i,(k,nm) in enumerate(MP):','if "PlWs" not in names:log("stopping: PlWs (plpool) missing");wd();raise SystemExit\nMP=MP+[("QW","PlWs")]\nMPB=MP+([("QS","PlC_S"),("QK","PlC_K"),("QT1","PlC_T1")] if BOOST else [])\nfor i,(k,nm) in enumerate(MPB):')
i0=s.index('c_w=cust(dm,fill(WPO)');i1=s.index('c_o=cust(dm,fill(OPA)')
new='''INS=INS+["QW"]+(["QS","QK","QT1"] if BOOST else [])
def wire(n_):
    for ci in n_.get_editor_property("inputs"):
        k=str(ci.get_editor_property("input_name"));MEL.connect_material_expressions(SRC[k],"",n_,k)
vi=node(dm,unreal.MaterialExpressionVertexInterpolator,-600,300)
ok_=False
if MERGE:
    try:
        c_w=cust(dm,fill(addboost(FLIGHT)),INS,-900,600,"GrainFlight",CT.CMOT_FLOAT3)
        o=unreal.CustomOutput();o.set_editor_property("output_name","INFO");o.set_editor_property("output_type",CT.CMOT_FLOAT4)
        c_w.set_editor_property("additional_outputs",[o]);wire(c_w)
        ok_=MEL.connect_material_expressions(c_w,'INFO',vi,'VS') or MEL.connect_material_expressions(c_w,'INFO',vi,'')
        log(f"merged node, INFO output linked {ok_}")
        if not ok_:MEL.delete_material_expression(dm,c_w)
    except Exception as ex:log(f"merged node failed {ex}");ok_=False
if not ok_:
    c_w=cust(dm,fill(addboost(WPO)),INS,-900,600,"GrainFlight",CT.CMOT_FLOAT3)
    c_i=cust(dm,fill(addboost(INFO)),INS,-900,300,"GrainInfo",CT.CMOT_FLOAT4)
    wire(c_w);wire(c_i)
    ok_=MEL.connect_material_expressions(c_i,'',vi,'VS') or MEL.connect_material_expressions(c_i,'',vi,'')
    log(f"two nodes, interp in {ok_}")
if TPASS=="amb":log(f"translucency after motion blur {ts(dm,'translucency_pass',unreal.MaterialTranslucencyPass.MTP_AFTER_MOTION_BLUR)}")
else:ts(dm,'translucency_pass',unreal.MaterialTranslucencyPass.MTP_BEFORE_DOF)
'''
s=s[:i0]+new+s[i1:]
rep('GLB=os.path.join(HERE,"SM_CV_SandGrains.glb")','GLB=os.path.join(HERE,"SM_CV_SandGrains.glb")\nOLDSM=[EAL.load_asset(p) for p in EAL.list_assets(R+"/Models/SandGrains",True,False)]\nOLDSM=[a for a in OLDSM if isinstance(a,unreal.StaticMesh)]\nif OLDSM and not globals().get("REIMPORT",False):log("mesh exists, not re-imported")\nelse:\n    pass')
i0=s.index('t=unreal.AssetImportTask()');i1=s.index('SM=None')
blk=s[i0:i1]
s=s[:i0]+''.join('    '+l+'\n' for l in blk.strip('\n').split('\n'))+s[i1:]
rep('"SM_CV_SandGrains.glb"','"SM_CV_SandGrainsT.glb"')
rep('R+"/Models/SandGrains"','R+"/Models/SandGrainsT"',3)
rep('log("SANDGRAINS DONE")','log("SANDGRAINS 21f DONE")')
open('cv_sandgrains21f.py','w').write(s)
import ast;ast.parse(s);print("parse ok")
