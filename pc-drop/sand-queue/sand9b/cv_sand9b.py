import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_sand9b.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] SAND9B "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SAND9B stop Play first");raise SystemExit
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

SIMR=[(' if(s>=-swl-150.0&&s<=150.0){\n  float hh=xl<c?ht:hi;float ax=abs(xl-c);', ' if(s>=-swl-900.0&&s<=900.0){\n  float hh=xl<c?ht:hi;float so=max(s,0.0)+max(-swl-s,0.0);float ax=length(float2(xl-c,so/Wb));'), ('*smoothstep(150.0,-50.0,s);if(tg<-1.0)', ';if(tg<-1.0)'), ('float ed=(xl<c?(c-ht)-xl:xl-(c+hi))*Wb;', 'float ed=(ax-hh)*Wb;'), ('*dry*smoothstep(150.0,-50.0,s);', '*dry*saturate(1.0-so/150.0);'), ('if(nn-hn0>0.613*cs*dg&&sn.g>0.3&&', 'if(nn-hn0>0.613*cs&&sn.g>0.55&&'), ('<0.4*scd*(i>=4?0.7:1.0))Fs=', '<0.4*scd*(i>=4?0.5:1.0))Fs='), ('Fs*saturate((lob-0.25)*4.0)', 'Fs*saturate((lob-0.15)*2.5)'), ('float dmax=lerp(35.0,150.0,kb)*sqrt(pc)*mv;', 'float dmax=lerp(35.0,150.0,kb*kb)*sqrt(pc)*mv;')]
NEARR=[('float3 c=Cb*lerp(float3(1,1,1),float3(0.84,0.80,0.75),dpt*wsim);', 'float3 c=Cb*lerp(float3(1,1,1),float3(0.84,0.80,0.75),dpt*0.35*wsim);'), ('c*=lerp(float3(1,1,1),float3(0.84,0.80,0.75),saturate(tk.g)*(1.0-wsim));', 'c*=lerp(float3(1,1,1),float3(0.74,0.68,0.62),saturate(tk.g*1.3)*(1.0-wsim));')]
WPOR=[('float z=g<-820.0?min(g+s,max(g,-832.0)):g+s;', 'float z=g<-820.0?min(g+s,max(g,-832.0)):max(g+s,min(g,-812.0));')]
FARR=[('return c*lerp(float3(1,1,1),float3(0.84,0.80,0.75),saturate(tk.g));', 'return c*lerp(float3(1,1,1),float3(0.74,0.68,0.62),saturate(tk.g*1.3));')]
TRKR=[('float2 o4[4]={float2(50,50),float2(-50,50),float2(50,-50),float2(-50,-50)};', 'float2 o4[4]={float2(100,100),float2(-100,100),float2(100,-100),float2(-100,-100)};')]
import json
BK=os.path.join(os.path.dirname(OUT),"sand9b_backup.json")
def cfind(m,desc):
    r=[e for e in walk(m) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))==desc]
    return r[0] if r else None
def stats(m,tag):
    try:
        st=MEL.get_statistics(m);log(f"{tag} compile stats ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
        if st.num_pixel_shader_instructions<=0:log(f"{tag} DID NOT COMPILE - open it and send me the error")
    except Exception as ex:log(f"{tag} stats {ex}")
SM=EAL.load_asset(M+"/M_CV_ScrapeSim");NM=EAL.load_asset(M+"/M_CV_SandNear");FM=EAL.load_asset(M+"/M_CV_Sand");TM=EAL.load_asset(M+"/M_CV_TrackSim")
T=[(SM,"ScrapeSim2",SIMR),(NM,"ScrapeTint",NEARR),(NM,"ScrapeWPO",WPOR),(FM,"TrackTint",FARR),(TM,"TrackSim7",TRKR)]
if STEP=="restore":
    if not os.path.exists(BK):log("no backup");wd();raise SystemExit
    b=json.load(open(BK))
    for m,d,_ in T:
        e=cfind(m,d)
        if e and d in b:m.modify();e.set_editor_property("code",b[d]);MEL.recompile_material(m);stats(m,d);log(f"restored {d} saved {EAL.save_loaded_asset(m)}")
    log("SAND9B RESTORE DONE");wd();raise SystemExit
nodes={d:cfind(m,d) for m,d,_ in T}
log("found "+" ".join(f"{d} {e is not None}" for d,e in nodes.items()))
if not os.path.exists(BK):json.dump({d:str(e.get_editor_property("code")) for d,e in nodes.items() if e},open(BK,"w"));log("backup written")
allok=True
for m,d,R in T:
    e=nodes[d]
    if e is None:allok=False;continue
    c=str(e.get_editor_property("code"));n=0
    for a,b in R:
        if b in c:n+=1;continue
        if c.count(a)!=1:log(f"{d}: line NOT FOUND: {a[:70]}");allok=False;continue
        c=c.replace(a,b);n+=1
    m.modify();e.set_editor_property("code",c);MEL.recompile_material(m);stats(m,d);log(f"{d}: {n}/{len(R)} edits, saved {EAL.save_loaded_asset(m)}")
_w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for n_ in ("RT_CV_Scrape0","RT_CV_Scrape1","RT_CV_Track0","RT_CV_Track1"):
    rt=EAL.load_asset(M+"/"+n_)
    if rt:unreal.RenderingLibrary.clear_render_target2d(_w,rt,unreal.LinearColor(0,0,0,0))
log("RTs cleared");log("SAND9B APPLY DONE" if allok else "SAND9B PARTIAL - send me the log");wd()
