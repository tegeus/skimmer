import os, unreal
M="/Game/CobraVanguard/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_blastdry.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] BLASTDRY "+str(m));L.append(str(m))
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] BLASTDRY stop Play first");raise SystemExit
m=EAL.load_asset(M+"/M_CV_SandBlast")
o=MEL.get_material_property_input_node(m,MP.MP_OPACITY)
log(f"opacity node {o.get_name() if o else None} {o.get_editor_property('description') if o else ''}")
gate=isinstance(o,unreal.MaterialExpressionMultiply) and str(o.get_editor_property("desc"))=="BlastDryGate"
if STEP=="restore":
    if gate:
        src=MEL.get_inputs_for_material_expression(m,o)[0];m.modify();log(f"restored {MEL.connect_material_property(src,'',MP.MP_OPACITY)}")
    else:log("no gate found, nothing to restore")
elif gate:log("gate already in place")
else:
    m.modify()
    try:
        for e in MEL.get_inputs_for_material_expression(m,o):log(f"  current opacity input {e.get_name() if e else None}")
    except Exception:pass
    c=MEL.create_material_expression(m,unreal.MaterialExpressionCollectionParameter,-500,500)
    c.set_editor_property("collection",EAL.load_asset(M+"/MPC_CV"));c.set_editor_property("parameter_name","SandDry")
    mu=MEL.create_material_expression(m,unreal.MaterialExpressionMultiply,-250,400);mu.set_editor_property("desc","BlastDryGate")
    log(f"a {MEL.connect_material_expressions(o,'',mu,'A')} b {MEL.connect_material_expressions(c,'',mu,'B')} opacity {MEL.connect_material_property(mu,'',MP.MP_OPACITY)}")
MEL.recompile_material(m);log(f"saved {EAL.save_loaded_asset(m)}")
log(f"BLASTDRY {STEP.upper()} DONE");open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
