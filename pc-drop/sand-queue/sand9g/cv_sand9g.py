import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_sand9g.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] SAND9G "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SAND9G stop Play first");raise SystemExit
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

SIMR=[('bool okp=dl>1.0&&dl<3000.0&&dl<V*0.2+200.0;', 'bool okp=dl>1.0&&dl<3000.0&&dl<V*0.2+200.0;bool tele=UP>0.5&&dl>3.0*V*max(DT,0.016)+3000.0;bool stale=(!okp)&&dl>1.0;'), ('if(UZ>0.0&&dry>0.01&&WD>2.0&&length(dxy)<swl+1500.0){', 'if((!stale)&&UZ>0.0&&dry>0.01&&WD>2.0&&length(dxy)<swl+1500.0){'), ('float dry=saturate(DR)*step(-800.0,GS(q));', 'float dry=saturate(DR)*smoothstep(-860.0,-740.0,GS(q));'), ('float ex=lerp(2.5,1.15,kb);', 'float ex=lerp(1.5,1.15,kb);'), ('float dpv=-RD(Ap+nI*lerp(0.32,0.5,kb)*Wb).r;float en=dpv>0.3*dmax?1.0:0.0;float uu=saturate((s+swl)/swl);float kk=lerp(1.0,lerp(clamp(dpv/max(dmax,1.0),0.3,2.5),1.0,uu),en);dmax*=kk;Wb*=sqrt(kk);', 'float2 dpc=Ap+nI*lerp(0.32,0.5,kb)*Wb;float2 dps=nI*Wb*0.15;float dpv=max(-min(min(min(RD(dpc).r,RD(dpc+dps).r),min(RD(dpc-dps).r,RD(dpc+2.0*dps).r)),RD(dpc-2.0*dps).r),0.0);float en=1.0;float uu=saturate((s+swl)/swl);float dtg=dpv>0.3*dmax?lerp(min(dpv,2.5*dmax),dmax,uu):min(dmax,dpv+0.06*max(s+swl,0.0));float kk=clamp(dtg/max(dmax,1.0),0.0,2.5);dmax*=kk;Wb*=sqrt(max(kk,0.09));'), ('*lerp(uu,1.0,en);', ';'), ('return float3(D,F,fl*0.3>0.05?-max(M,0.01):M);', 'if(tele)return float3(0,0,0);return float3(D,F,fl*0.3>0.05?-max(M,0.01):M);')]
import json
BK=os.path.join(os.path.dirname(OUT),"sand9g_backup.json")
def cfind(m,desc):
    r=[e for e in walk(m) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))==desc]
    return r[0] if r else None
def stats(m,tag):
    try:
        st=MEL.get_statistics(m);log(f"{tag} compile stats ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
        if st.num_pixel_shader_instructions<=0:log(f"{tag} DID NOT COMPILE - open it and send me the error")
    except Exception as ex:log(f"{tag} stats {ex}")
SM=EAL.load_asset(M+"/M_CV_ScrapeSim")
T=[(SM,"ScrapeSim2",SIMR)]
if STEP=="restore":
    if not os.path.exists(BK):log("no backup");wd();raise SystemExit
    b=json.load(open(BK))
    for m,d,_ in T:
        e=cfind(m,d)
        if e and d in b:m.modify();e.set_editor_property("code",b[d]);MEL.recompile_material(m);stats(m,d);log(f"restored {d} saved {EAL.save_loaded_asset(m)}")
    log("SAND9G RESTORE DONE");wd();raise SystemExit
nodes={d:cfind(m,d) for m,d,_ in T}
log("found "+" ".join(f"{d} {e is not None}" for d,e in nodes.items()))
if not os.path.exists(BK):json.dump({d:str(e.get_editor_property("code")) for d,e in nodes.items() if e},open(BK,"w"));log("backup written")
allok=True
for m,d,R in T:
    e=nodes[d]
    if e is None:allok=False;continue
    c=str(e.get_editor_property("code"));n=0
    for a,b in R:
        if a=='*':c=b;n+=1;continue
        if b in c and a not in c:n+=1;continue
        if c.count(a)!=1:log(f"{d}: line NOT FOUND: {a[:70]}");allok=False;continue
        c=c.replace(a,b);n+=1
    m.modify();e.set_editor_property("code",c);MEL.recompile_material(m);stats(m,d);log(f"{d}: {n}/{len(R)} edits, saved {EAL.save_loaded_asset(m)}")
_w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for n_ in ("RT_CV_Scrape0","RT_CV_Scrape1","RT_CV_Track0","RT_CV_Track1"):
    rt=EAL.load_asset(M+"/"+n_)
    if rt:unreal.RenderingLibrary.clear_render_target2d(_w,rt,unreal.LinearColor(0,0,0,0))
log("RTs cleared");log("SAND9G APPLY DONE" if allok else "SAND9G PARTIAL - send me the log");wd()
