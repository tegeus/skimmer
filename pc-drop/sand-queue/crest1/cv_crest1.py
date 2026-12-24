import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_crest1.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] CREST1 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] CREST1 stop Play first");raise SystemExit
def ts(o,p,v):
    try:o.set_editor_property(p,v);return True
    except Exception as e:log(f"set {p}: {e}");return False
def node(m,c,x,y,**k):
    e=MEL.create_material_expression(m,c,x,y)
    for a,b in k.items():ts(e,a,b)
    return e
def walk(m):
    seen={};st=[]
    for pn in dir(unreal.MaterialProperty):
        if not pn.startswith("MP_"):continue
        try:e=MEL.get_material_property_input_node(m,getattr(unreal.MaterialProperty,pn))
        except Exception:e=None
        if e:st.append(e)
    while st:
        e=st.pop();k=e.get_path_name()
        if k in seen:continue
        seen[k]=e
        try:
            for x in MEL.get_inputs_for_material_expression(m,e):
                if x:st.append(x)
        except Exception:pass
    return list(seen.values())
def cinputs(m,e):
    nms=[str(c.get_editor_property("input_name")) for c in e.get_editor_property("inputs")]
    return dict(zip(nms,MEL.get_inputs_for_material_expression(m,e)))
mpc=EAL.load_asset(M+"/MPC_CV")
pn={str(p.get_editor_property("parameter_name")):float(p.get_editor_property("default_value")) for p in mpc.get_editor_property("scalar_parameters")}
for k in ("ScrapeOn","GrooveOn","ShipVX","ShipVY","Thrust","TrailYaw","TrailPressure","WingX","WingY","WingDig","SandDry","WingZ","WingSX","WingFX","WingUZ","SimCX","SimV","OldSpray","OldPlumes","NearDepth"):log(f"mpc {k} {'default '+str(pn[k]) if k in pn else 'MISSING'}")
def mpin(m,name,x,y):
    c=node(m,unreal.MaterialExpressionCollectionParameter,x,y);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",name)
    v=node(m,unreal.MaterialExpressionAdd,x+200,y,const_b=0.0);MEL.connect_material_expressions(c,"",v,"A");return v
def set_mpc(name,val):
    a=list(mpc.get_editor_property("scalar_parameters"))
    for p in a:
        if str(p.get_editor_property("parameter_name"))==name:p.set_editor_property("default_value",val)
    mpc.modify();mpc.set_editor_property("scalar_parameters",a);log(f"mpc {name}={val} saved {EAL.save_loaded_asset(mpc)}")
def add_mpc(name,val=0.0):
    a=list(mpc.get_editor_property("scalar_parameters"))
    if any(str(p.get_editor_property("parameter_name"))==name for p in a):log(f"mpc {name} exists");return
    p=unreal.CollectionScalarParameter();p.set_editor_property("parameter_name",name);p.set_editor_property("default_value",val);a.append(p)
    mpc.modify();mpc.set_editor_property("scalar_parameters",a);log(f"mpc +{name} saved {EAL.save_loaded_asset(mpc)}")

import json
BK=os.path.join(os.path.dirname(OUT),"crest1_backup.json")
FM=EAL.load_asset(M+"/M_CV_Sand")
CODE='static const float TVM[25]={0,1,2,1,3,2,3,0,2,1,1,0,3,1,2,3,2,1,0,1,1,3,2,3,0};\n#define TVC(a) (floor((a)/204800.0+0.5))\n#define TVK(a) ((int)(TVC(a)-5.0*floor(TVC(a)/5.0)))\n#define GS(q) Texture2DSampleLevel(G,GSampler,float2((frac((q).x/204800.0+0.5)+0.000244140625+TVM[TVK((q).y)*5+TVK((q).x)])*0.25,frac((q).y/204800.0+0.5)-0.000244140625),0).r\nfloat e=100.0;float2 q=WP.xy;\nfloat hx=GS(q+float2(e,0.0))-GS(q-float2(e,0.0));float hy=GS(q+float2(0.0,e))-GS(q-float2(0.0,e));\nfloat3 nt=normalize(float3(-hx,-hy,2.0*e));\nfloat3 nv=normalize(N);\nfloat w=saturate(ON)*(nv.z>0.2?1.0:0.0);\nreturn normalize(lerp(nv,nt,w));\n'
def allx(m):
    try:return list(m.get_editor_property("expressions"))
    except Exception:return walk(m)
def innames(e):
    try:return [str(n) for n in MEL.get_material_expression_input_names(e)]
    except Exception as ex:log(f"input names {ex}");return []
def consumers(m,src):
    r=[]
    for e in walk(m):
        try:ins=MEL.get_inputs_for_material_expression(m,e)
        except Exception:continue
        nm=innames(e)
        for k,x in enumerate(ins):
            if x and x.get_path_name()==src.get_path_name():r.append((e,nm[k] if k<len(nm) else ""))
    return r
tsn=FM.get_editor_property("tangent_space_normal")
log(f"M_CV_Sand tangent_space_normal {tsn}")
try:
    nn=MEL.get_material_property_input_node(FM,MP.MP_NORMAL);log(f"Normal pin fed by {nn.get_name() if nn else None} {str(nn.get_editor_property('description')) if nn and isinstance(nn,unreal.MaterialExpressionCustom) else ''}")
except Exception as ex:log(f"normal pin {ex}")
VN=[e for e in walk(FM) if isinstance(e,unreal.MaterialExpressionVertexNormalWS)]
log(f"VertexNormalWS nodes {len(VN)}")
for v in VN:
    for e,p in consumers(FM,v):log(f"  {v.get_name()} -> {e.get_name()} {str(e.get_editor_property('description')) if isinstance(e,unreal.MaterialExpressionCustom) else type(e).__name__}.{p}")
if STEP=="inspect":log("CREST1 INSPECT DONE");wd();raise SystemExit
if STEP=="restore":
    if not os.path.exists(BK):log("no backup");wd();raise SystemExit
    b=json.load(open(BK));cn=[e for e in walk(FM) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="CrestNormal"]
    vmap={v.get_path_name():v for v in allx(FM) if isinstance(v,unreal.MaterialExpressionVertexNormalWS)}
    ex={e.get_path_name():e for e in allx(FM)}
    FM.modify()
    for v,e,p in b["links"]:
        if v in vmap and e in ex:MEL.connect_material_expressions(vmap[v],"",ex[e],p)
    for c in cn:MEL.delete_material_expression(FM,c)
    MEL.recompile_material(FM);stats(FM,"M_CV_Sand");log(f"restored, saved {EAL.save_loaded_asset(FM)}");log("CREST1 RESTORE DONE");wd();raise SystemExit
if tsn and not globals().get("FORCE",False):log("tangent-space normal output: not applied, send me this log");wd();raise SystemExit
if any(isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="CrestNormal" for e in walk(FM)):log("CrestNormal already there");wd();raise SystemExit
tex=None
for p in (R+"/Textures/T_CV_GroundFineAtlas",M+"/T_CV_GroundFineAtlas"):
    if EAL.does_asset_exist(p):tex=EAL.load_asset(p);break
if tex is None:
    for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(R,recursive=True):
        if str(a.asset_name)=="T_CV_GroundFineAtlas":tex=a.get_asset();break
log(f"atlas {tex.get_path_name() if tex else None}")
if tex is None:wd();raise SystemExit
add_mpc("CrestOn",1.0)
links=[]
FM.modify()
for i,v in enumerate(VN):
    cs=consumers(FM,v)
    if not cs:continue
    c=node(FM,unreal.MaterialExpressionCustom,-3400,-400+i*300);ts(c,"description","CrestNormal");ts(c,"code",CODE);ts(c,"output_type",F3)
    ins=[]
    for n_ in ("N","WP","G","ON"):ci=unreal.CustomInput();ci.set_editor_property("input_name",n_);ins.append(ci)
    c.set_editor_property("inputs",ins)
    MEL.connect_material_expressions(v,"",c,"N")
    MEL.connect_material_expressions(node(FM,unreal.MaterialExpressionWorldPosition,-3800,-300+i*300),"",c,"WP")
    MEL.connect_material_expressions(node(FM,unreal.MaterialExpressionTextureObject,-3800,-200+i*300,texture=tex),"",c,"G")
    MEL.connect_material_expressions(mpin(FM,"CrestOn",-4100,-100+i*300),"",c,"ON")
    for e,p in cs:
        MEL.connect_material_expressions(c,"",e,p);links.append([v.get_path_name(),e.get_path_name(),p])
    log(f"CrestNormal inserted after {v.get_name()} for {len(cs)} inputs")
json.dump({"links":links},open(BK,"w"))
MEL.recompile_material(FM);stats(FM,"M_CV_Sand");log(f"M_CV_Sand saved {EAL.save_loaded_asset(FM)}")
log("CREST1 APPLY DONE" if links else "CREST1 NOTHING LINKED - send me the log");wd()
