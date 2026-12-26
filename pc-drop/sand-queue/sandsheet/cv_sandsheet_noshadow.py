import os, unreal
STEP=globals().get("STEP","apply")
R="/Game/CobraVanguard";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;BEL=unreal.BlueprintEditorLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_sandsheet_noshadow.txt");L=[]
def log(m):unreal.log("[CobraVanguard] SANDSHEET "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
def ts(o,p,v):
    try:o.set_editor_property(p,v);return True
    except Exception as e:log(f"set {p} failed {e}");return False
def node(m,c,x,y,**k):
    e=MEL.create_material_expression(m,c,x,y)
    for a,b in k.items():e.set_editor_property(a,b)
    return e
def cust(m,code,ins,x,y,d,t):
    n=node(m,unreal.MaterialExpressionCustom,x,y,code=code,description=d,output_type=t);l=[]
    for nm in ins:
        c=unreal.CustomInput();c.set_editor_property("input_name",nm);l.append(c)
    n.set_editor_property("inputs",l);return n
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:unreal.log_error("[CobraVanguard] Stop Play first");raise SystemExit
HERE=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","sandsheet")
bp=EAL.load_asset(R+"/Blueprints/BP_CobraVanguard")
SS=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);SDL=unreal.SubobjectDataBlueprintFunctionLibrary
def comps():
    out=[];root=None
    for h in SS.k2_gather_subobject_data_for_blueprint(bp):
        o=SDL.get_object(SDL.get_data(h))
        if o is None:continue
        if isinstance(o,unreal.SceneComponent) and root is None and not isinstance(o,unreal.SceneCaptureComponent2D):root=h
        out.append((h,o))
    return out,root
def save_bp():
    BEL.compile_blueprint(bp);bp.modify();log(f"bp saved {EAL.save_loaded_asset(bp,False)}")

props=("cast_shadow","cast_dynamic_shadow","cast_static_shadow","cast_volumetric_translucent_shadow","cast_contact_shadow","cast_far_shadow","cast_inset_shadow","cast_hidden_shadow","cast_shadow_as_two_sided","affect_distance_field_lighting")
def rd(o):
    out={}
    for p in props:
        try:out[p]=o.get_editor_property(p)
        except Exception as e:out[p]="n/a"
    return out
cs,_=comps();n=0
for h,o in cs:
    if o.get_name().startswith("SandSheet"):
        log(f"before {o.get_name()} {rd(o)}")
        if STEP!="check":
            o.modify()
            for p in props:
                try:o.set_editor_property(p,False)
                except Exception:pass
            log(f"after {rd(o)}");n+=1
dm=EAL.load_asset(R+"/Materials/M_CV_SandSheet")
for p in ("cast_dynamic_shadow_as_masked",):
    try:log(f"material {p} {dm.get_editor_property(p)}")
    except Exception:log(f"material {p} n/a")
if STEP!="check":
    try:dm.modify();dm.set_editor_property("cast_dynamic_shadow_as_masked",False);MEL.recompile_material(dm);log(f"material saved {EAL.save_loaded_asset(dm,False)}")
    except Exception as e:log(f"material {e}")
    save_bp()
    bp2=EAL.load_asset(R+"/Blueprints/BP_CobraVanguard")
    for h in SS.k2_gather_subobject_data_for_blueprint(bp2):
        o=SDL.get_object(SDL.get_data(h))
        if o is not None and o.get_name().startswith("SandSheet"):log(f"reloaded {rd(o)}")
log(f"SANDSHEET NOSHADOW {STEP} {n}");wd()
