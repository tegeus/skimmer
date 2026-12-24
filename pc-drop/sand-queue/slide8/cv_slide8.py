import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_slide8.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] SLIDE8 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SLIDE8 stop Play first");raise SystemExit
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
BK=os.path.join(os.path.dirname(OUT),"slide8_backup.json")
def cfind(m,desc):
    r=[e for e in walk(m) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))==desc]
    return r[0] if r else None
def stats(m,tag):
    try:
        st=MEL.get_statistics(m);log(f"{tag} compile stats ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
        if st.num_pixel_shader_instructions<=0:log(f"{tag} DID NOT COMPILE - open it and send me the error")
    except Exception as ex:log(f"{tag} stats {ex}")
def neg(m):
    for p in ("allow_negative_emissive_color","b_allow_negative_emissive_color"):
        try:return p,bool(m.get_editor_property(p))
        except Exception:pass
    return None,None
def setneg(m,v):
    p,cur=neg(m)
    if p is None:log(f"{m.get_name()} has no allow_negative_emissive_color property - tell me the UE version");return False
    m.modify();m.set_editor_property(p,v);MEL.recompile_material(m);stats(m,m.get_name())
    log(f"{m.get_name()} {p} {cur} -> {neg(m)[1]} saved {EAL.save_loaded_asset(m)}");return True
SM=EAL.load_asset(M+"/M_CV_ScrapeSim");NM=EAL.load_asset(M+"/M_CV_SandNear");TM=EAL.load_asset(M+"/M_CV_TrackSim")
for m in (SM,TM,NM):log(f"{m.get_name()} allow negative emissive now {neg(m)}")
nt=cfind(NM,"ScrapeTint")
_w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def clear():
    for n in ("RT_CV_Scrape0","RT_CV_Scrape1","RT_CV_Track0","RT_CV_Track1"):
        rt=EAL.load_asset(M+"/"+n)
        if rt:unreal.RenderingLibrary.clear_render_target2d(_w,rt,unreal.LinearColor(0,0,0,0))
    log("scrape and track RTs cleared")
if STEP=="restore":
    setneg(SM,False)
    if os.path.exists(BK) and nt:
        b=json.load(open(BK));NM.modify();nt.set_editor_property("code",b["ScrapeTint"]);MEL.recompile_material(NM);stats(NM,"M_CV_SandNear");log(f"ScrapeTint restored saved {EAL.save_loaded_asset(NM)}")
    clear();log("SLIDE8 RESTORE DONE");wd();raise SystemExit
if nt is None:log("ScrapeTint NOT FOUND - stop");wd();raise SystemExit
tc=str(nt.get_editor_property("code"))
if not os.path.exists(BK):json.dump({"ScrapeTint":tc},open(BK,"w"));log("backup written")
A="float f=s.g*inn;"
D3=r"""if(TDB>2.5){float3 dc=float3(saturate(s.r/30.0),saturate(abs(s.b)*4.0),saturate(-s.r/30.0))*inn+Cb*0.1;if(s.b<-0.02&&inn>0.5)dc=float3(1,1,1);return dc;}
"""
if "TDB>2.5" in tc:log("raw channel view already in")
elif A in tc and "TDB" in tc:
    NM.modify();nt.set_editor_property("code",tc.replace(A,D3+A,1));MEL.recompile_material(NM);stats(NM,"M_CV_SandNear");log(f"raw channel view (TrackDbg 3) added, near saved {EAL.save_loaded_asset(NM)}")
else:log(f"ScrapeTint anchor {A in tc} TDB {'TDB' in tc} - raw view NOT added, is slide7 in?")
ok=setneg(SM,True)
setneg(TM,True)
clear()
log("SLIDE8 APPLY DONE" if ok else "SLIDE8 FAILED: flag not set");wd()
