import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_hovertint.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] HOVERTINT "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] HOVERTINT stop Play first");raise SystemExit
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

OLDC="float3 c=Cb*lerp(float3(1,1,1),float3(0.86,0.82,0.78),f*0.75);"
NEWC="float dpt=saturate(-s.r/60.0);float3 c=Cb*lerp(float3(1,1,1),float3(0.95,0.93,0.91),f*dpt*0.7);"
NM=EAL.load_asset(M+"/M_CV_SandNear")
nd=[e for e in walk(NM) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="ScrapeTint"]
if not nd:log("ScrapeTint node NOT FOUND");wd();raise SystemExit
c=str(nd[0].get_editor_property("code"))
if STEP=="restore":a,b=NEWC,OLDC
else:a,b=OLDC,NEWC
if a not in c:log(f"pattern not found (already {STEP}?) found new={NEWC in c} old={OLDC in c}");wd();raise SystemExit
NM.modify();nd[0].set_editor_property("code",c.replace(a,b));MEL.recompile_material(NM)
log(f"{STEP} done saved {EAL.save_loaded_asset(NM,False)}");wd()
