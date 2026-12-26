import os, json, hashlib, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_bandiso.txt")
BK=os.path.join(os.path.dirname(OUT),"bandiso_backup.json")
STEP=globals().get("STEP","base")
L=[]
def log(m):unreal.log("[CobraVanguard] BANDISO "+str(m));L.append(str(m))
def wd():open(OUT,"a",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] BANDISO stop Play first");raise SystemExit
PASS={"ScrapeWPO":"return W;","ScrapeNormal":"return normalize(Nb);","ScrapeTint":"return Cb;","TrailShape":"return normalize(Nr);","TrailColour":"return C;"}
SUB={"nowipe":{"ScrapeNormal":[("lerp(nw,ng,0.6*m)","lerp(nw,ng,0.0*m)"),("lerp(nb,ng,0.6*m)","lerp(nb,ng,0.0*m)")]}}
STATES={"base":[],"nowpo":["ScrapeWPO"],"nonrm":["ScrapeNormal"],"nowipe":[],"notint":["ScrapeTint"],"notrail":["TrailShape","TrailColour"],"nodisplay":["ScrapeWPO","ScrapeNormal","ScrapeTint"],"restore":[]}
if STEP not in STATES:log("unknown STEP "+STEP);wd();raise SystemExit
m=EAL.load_asset(M+"/M_CV_SandNear")
MP=unreal.MaterialProperty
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

SIMR=[('float tg=-dmax*(1.0-pow(saturate(ax/hh),ex))', 'float tg=-dmax*(1.0-pow(saturate(sqrt(ax*ax+4900.0/(Wb*Wb))/hh),ex))')]
WBR=[('*','return float4(0.0,0.0,0.0,0.0);')]
import json
def cfind(m,desc):
    r=[e for e in walk(m) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))==desc]
    return r[0] if r else None
N={d:cfind(m,d) for d in PASS}
log(f"STEP {STEP} found "+" ".join(f"{d} {e is not None}" for d,e in N.items()))
if any(e is None for e in N.values()):log("node missing - send me this log");wd();raise SystemExit
if not os.path.exists(BK):json.dump({d:str(e.get_editor_property("code")) for d,e in N.items()},open(BK,"w"));log("backup written")
b=json.load(open(BK))
m.modify()
for d,e in N.items():
    c=PASS[d] if d in STATES[STEP] else b[d]
    for x,y in SUB.get(STEP,{}).get(d,[]):
        if c.count(x)<1:log(f"{d}: sub NOT FOUND {x}")
        c=c.replace(x,y)
    e.set_editor_property("code",c)
MEL.recompile_material(m)
for d,e in N.items():
    c=str(e.get_editor_property("code"));log(f"{d} {'PASS' if c==PASS[d] else ('ORIG' if c==b[d] else 'EDITED')} md5 {hashlib.md5(c.encode()).hexdigest()[:8]}")
try:
    st=MEL.get_statistics(m);log(f"compile ps {st.num_pixel_shader_instructions} vs {st.num_vertex_shader_instructions}")
except Exception as ex:log(f"stats {ex}")
log(f"saved {EAL.save_loaded_asset(m,False)}")
if STEP=="restore":
    os.remove(BK);log("backup removed, all five nodes original")
log("BANDISO DONE");wd()
