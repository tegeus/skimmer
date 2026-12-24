import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_slidedbg.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] SLIDEDBG "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SLIDEDBG stop Play first");raise SystemExit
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
def add_mpc(name,val=0.0):
    a=list(mpc.get_editor_property("scalar_parameters"))
    if any(str(p.get_editor_property("parameter_name"))==name for p in a):log(f"mpc {name} exists");return
    p=unreal.CollectionScalarParameter();p.set_editor_property("parameter_name",name);p.set_editor_property("default_value",val);a.append(p)
    mpc.modify();mpc.set_editor_property("scalar_parameters",a);log(f"mpc +{name} saved {EAL.save_loaded_asset(mpc)}")
def mpin(m,name,x,y):
    c=node(m,unreal.MaterialExpressionCollectionParameter,x,y);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",name);return c
NM=EAL.load_asset(M+"/M_CV_SandNear")
tn=[e for e in walk(NM) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="ScrapeTint"]
if not tn:log("ScrapeTint NOT FOUND");wd();raise SystemExit
t=tn[0];code=str(t.get_editor_property("code"))
A="return c*(1.0+(sw-0.5)*0.45*fl);"
B="float3 oc=c*(1.0+(sw-0.5)*0.45*fl);\nif(DBG>1.5)return float3(saturate(DTV*20.0),saturate(DTV*20.0),0.0);\nif(DBG>0.5)return float3(saturate(s.g),saturate(s.b*0.3),saturate(abs(s.r)/100.0))*inn+Cb*0.15;\nreturn oc;"
if STEP=="restore":
    if B in code:NM.modify();t.set_editor_property("code",code.replace(B,A));MEL.recompile_material(NM);log(f"restored saved {EAL.save_loaded_asset(NM)}")
    else:log("debug code not present")
    wd();raise SystemExit
if A not in code and B not in code:log("tint return line not found (is slide4b in?)");wd();raise SystemExit
add_mpc("ScrapeDbg",0.0);add_mpc("SimDT",0.0333)
ins=list(t.get_editor_property("inputs"));names=[str(i.get_editor_property("input_name")) for i in ins]
NM.modify()
for nm in ("DBG","DTV"):
    if nm not in names:ci=unreal.CustomInput();ci.set_editor_property("input_name",nm);ins.append(ci)
t.set_editor_property("inputs",ins)
log(f"DBG wired {MEL.connect_material_expressions(mpin(NM,'ScrapeDbg',-2400,-1300),'',t,'DBG')}")
log(f"DTV wired {MEL.connect_material_expressions(mpin(NM,'SimDT',-2400,-1200),'',t,'DTV')}")
if A in code:t.set_editor_property("code",code.replace(A,B))
MEL.recompile_material(NM);log(f"debug view saved {EAL.save_loaded_asset(NM)}");log("SLIDEDBG DONE");wd()
