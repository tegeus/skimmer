import os, unreal
EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
FX="/Game/CobraVanguard/FX"
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_plume16_mats.txt")
L=[]
def log(m):unreal.log("[CobraVanguard] PLUME16 "+str(m));L.append(str(m))
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] PLUME16 stop Play first");raise SystemExit
d=f"{FX}/M_CV_GrainSand2"
if EAL.does_asset_exist(d):g=EAL.load_asset(d);log("M_CV_GrainSand2 exists, reused")
else:g=EAL.duplicate_asset(f"{FX}/M_CV_GrainSand",d);log(f"M_CV_GrainSand2 duplicated {g is not None}")
g.modify()
r=MEL.create_material_expression(g,unreal.MaterialExpressionConstant,-500,800);r.set_editor_property("r",1.0)
s=MEL.create_material_expression(g,unreal.MaterialExpressionConstant,-500,900);s.set_editor_property("r",0.1)
log(f"roughness 1 {MEL.connect_material_property(r,'',MP.MP_ROUGHNESS)} specular 0.1 {MEL.connect_material_property(s,'',MP.MP_SPECULAR)}")
MEL.recompile_material(g)
try:st=MEL.get_statistics(g);log(f"compile ps {st.num_pixel_shader_instructions}")
except Exception as ex:log(f"stats {ex}")
log(f"saved {EAL.save_loaded_asset(g,False)}");log("PLUME16 MATS DONE")
open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
