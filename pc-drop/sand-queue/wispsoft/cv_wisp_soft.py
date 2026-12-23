import os, unreal
M="/Game/CobraVanguard/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_wispsoft.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] WISPSOFT "+str(m));L.append(str(m))
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] WISPSOFT stop Play first");raise SystemExit
RW=[("float L=3.0;","float L=1.1;")]
RO=[("float L=3.0;","float L=1.1;"),
    ("float gd=smoothstep(500.0,900.0,","float gd=smoothstep(150.0,450.0,"),
    ("return gd*pow(saturate(1.0-age/L),1.4)*","float bu=smoothstep(0.2,0.8,0.5+0.35*sin(e*23.0+1.7)+0.25*sin(e*57.0+0.3)+0.2*sin(U.y*7.0+e*31.0));\nreturn bu*gd*pow(saturate(1.0-age/L),2.0)*")]
if STEP=="restore":RW=[(b,a) for a,b in RW];RO=[(b,a) for a,b in RO]
m=EAL.load_asset(M+"/M_CV_Wisp6")
nodes={"WispPath":MEL.get_material_property_input_node(m,MP.MP_WORLD_POSITION_OFFSET),"WispOpacity":MEL.get_material_property_input_node(m,MP.MP_OPACITY)}
tot=0;want=0
for nm,rep in (("WispPath",RW),("WispOpacity",RO)):
    n=nodes[nm];log(f"{nm} node {n.get_name() if n else None} desc {n.get_editor_property('description') if isinstance(n,unreal.MaterialExpressionCustom) else '-'}")
    if not isinstance(n,unreal.MaterialExpressionCustom):log(f"{nm} not a custom node, skipped");continue
    code=str(n.get_editor_property("code"))
    for a,b in rep:
        want+=1
        if a in code:code=code.replace(a,b);tot+=1;log(f"  ok: {b.splitlines()[0]}")
        else:log(f"  NOT FOUND: {a.splitlines()[0]}")
    m.modify();n.set_editor_property("code",code)
MEL.recompile_material(m);log(f"saved {EAL.save_loaded_asset(m)} changes {tot}/{want}")
log(f"WISPSOFT {STEP.upper()} DONE");open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
