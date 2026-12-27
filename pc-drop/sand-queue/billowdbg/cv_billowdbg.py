import os, json, unreal
STEP=globals().get("STEP","show");DBG=int(globals().get("DBG",1))
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
PD_=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
OUT=os.path.join(PD_,"Scripts","claude","diag_billowdbg.txt");BK=os.path.join(PD_,"Scripts","claude","billowdbg_backup.json");L=[]
def log(m):unreal.log("[CobraVanguard] BILLOWDBG "+str(m));L.append(str(m))
def wd():open(OUT,"a",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:unreal.log_error("[CobraVanguard] Stop Play first");raise SystemExit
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
M=EAL.load_asset(R+"/Materials/M_CV_SandBillow")
if M is None:log("stopping: M_CV_SandBillow not found");wd();raise SystemExit
ns=[e for e in walk(M) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description")) in ("BillowShade","BillowAlpha")]
log(f"nodes {[str(e.get_editor_property('description')) for e in ns]}")
if not ns:log("stopping: BillowShade not found");wd();raise SystemExit
bk=json.load(open(BK)) if os.path.exists(BK) else {}
for e in ns:
    d=str(e.get_editor_property("description"))
    if d not in bk:bk[d]=str(e.get_editor_property("code"))
json.dump(bk,open(BK,"w"))
D={1:"OPA=OPA;return float3(Ld,Ld,Ld);",
2:"return INFO2.xyz*0.5+0.5;",
3:"return A.rgb;",
4:"return float3(B.x,B.y,at);",
5:"return float3(L,L,L)*0.5;",
6:"return base;",
7:"OPA=at>0.02?1.0:0.0;return float3(OPA,OPA,OPA)*0.5;",
8:"return sc;",
9:"OPA=0.0;return float3(0,0,0);"}
for e in ns:
    d=str(e.get_editor_property("description"));c=bk[d]
    if STEP=="show":
        if DBG not in D:log(f"unknown DBG {DBG}");break
        dc=D[DBG]
        if d=="BillowShade":
            if c.count("return max(c,0.0);")!=1:log("stopping: end of BillowShade not found");break
            nc=c.replace("return max(c,0.0);",dc)
        else:
            i=c.rfind("return OPA;");ins={7:"OPA=at>0.02?1.0:0.0;",9:"OPA=0.0;"}.get(DBG,"")
            nc=c[:i]+ins+c[i:]
        e.set_editor_property("code",nc);log(f"{d} debug {DBG}")
    else:
        e.set_editor_property("code",c);log(f"{d} restored")
M.modify();MEL.recompile_material(M);log(f"saved {EAL.save_loaded_asset(M,False)}")
try:
    dl=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(x,unreal.DirectionalLight)]
    for x in dl:log(f"sun {x.get_name()} rot {x.get_actor_rotation()} fwd {x.get_actor_forward_vector()} intensity {x.light_component.intensity}")
except Exception as ex:log(f"sun read {ex}")
if STEP=="restore":
    try:os.remove(BK)
    except Exception:pass
log("BILLOWDBG DONE");wd()
