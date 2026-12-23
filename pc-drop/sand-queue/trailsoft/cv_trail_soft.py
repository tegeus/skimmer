import os, unreal
M="/Game/CobraVanguard/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_trailsoft.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] TRAILSOFT "+str(m));L.append(str(m))
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] TRAILSOFT stop Play first");raise SystemExit
R=[("float inside = 1.0 - smoothstep(-1.5, 1.0, d);","float inside = 1.0 - smoothstep(-6.0, 1.5, d);"),
   ("float ringW = 1.6 + 2.0 * S;","float ringW = 3.2 + 3.0 * S;"),
   ("float berm = 0.38 * P","float berm = 0.24 * P"),
   ("float depth = 0.55 * P","float depth = 0.40 * P")]
if STEP=="restore":R=[(b,a) for a,b in R]
B=EAL.load_asset(M+"/M_CV_SandBrush");n=None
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
for e in walk(B):
    if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="ShipStamp":n=e
code=str(n.get_editor_property("code"));log("--- before ---\n"+code+"\n---")
hit=0
for a,b in R:
    if a in code:code=code.replace(a,b);hit+=1;log(f"ok: {b}")
    else:log(f"NOT FOUND: {a}")
if hit:
    B.modify();n.set_editor_property("code",code);MEL.recompile_material(B);log(f"brush saved {EAL.save_loaded_asset(B)} changes {hit}/{len(R)}")
log(f"TRAILSOFT {STEP.upper()} DONE");open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
