import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_sand9.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] SAND9 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SAND9 stop Play first");raise SystemExit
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

SIMR=[('float h0=hn0+D;float T0=0.70*cs;', 'float h0=hn0+D;float T0=0.675*cs;'), ('float Te=T0*(0.85+0.3*vn)*dg;', 'float Te=T0*(0.95+0.1*vn)*dg;'), ('*scd*kw;\n float Td=0.4877*cs*(0.9+0.2*vn)*(1.0+0.32*(rl-0.5))*dg;', '*scd*kw*(1.0-0.92*(1.0-smoothstep(-800.0,-550.0,min(hn0,nn))));\n float Td=0.613*cs*(0.96+0.08*vn)*(1.0+0.1*(rl-0.5))*dg;'), ('float xl=l/(Wb*(1.0+0.08*nz));', 'float xl=l/(Wb*(1.0+0.04*nz));'), (' float Wb=lerp(620.0,320.0,kb)*(0.6+0.4*pc)*mv;float dmax=lerp(95.0,150.0,kb)*sqrt(pc)*mv;', ' float Wb=lerp(620.0,320.0,kb)*(0.6+0.4*pc)*mv;float dmax=lerp(35.0,150.0,kb)*sqrt(pc)*mv;'), ('float c=lerp(0.32,0.5,kb);float ex=lerp(4.0,1.15,kb);float ht=0.5*lerp(0.6,1.0,kb);float hi=0.5*lerp(1.3,1.0,kb);', 'float c=lerp(0.32,0.5,kb);float ex=lerp(2.5,1.15,kb);float ht=0.5*lerp(0.6,1.0,kb);float hi=0.5*lerp(1.3,1.0,kb);float xt=0.8*dmax/(0.62*Wb);float Ac=dmax*Wb*(ht+hi+2.0*xt)*0.55*1.300*lerp(0.9,0.45,saturate(V/10000.0));ht+=xt;hi+=xt;'), ('if(ax<hh){float tg=-dmax*(1.0-pow(saturate(ax/hh),ex))*(1.0+0.12*nz)*dry;', 'if(ax<hh){float tg=-dmax*(1.0-pow(saturate(ax/hh),ex))*(1.0+0.05*nz)*dry;tg=max(tg,-0.62*(hh-ax)*Wb*(1.0+0.03*nz))*smoothstep(150.0,-50.0,s);'), ('float bw2=lerp(150.0,120.0,kb)+0.5*dmax;', 'float As=Ac*(xl<c?0.73:0.27);float bw2=max(220.0,sqrt(As/0.11));'), ('float h=min(0.4*dmax*bb*(xl<c?1.3:0.8)*(0.75+0.25*nz),120.0)*dry;', 'float h=min(min(As/(0.5*bw2)*bb*(0.9+0.1*nz),min(0.7*dmax,160.0)),0.62*max(bw2-ed,0.0))*dry*smoothstep(150.0,-50.0,s);'), ('float dg=i>=4?1.41421:1.0;float kw=i>=4?0.5:0.75;', 'float dg=i>=4?1.41421:1.0;float kw=i>=4?0.65:0.75;'), (' float hl=frac(sin(dot(mid*1.3+tb*0.71,float2(91.7,47.3)))*43758.5453);', ' float hl=frac(sin(dot(mid*1.3+tq*0.71,float2(91.7,47.3)))*43758.5453);'), ('if(hl<0.25*scd)Fl=max(Fl,sn.g*0.85);', 'if(hl<0.4*scd)Fl=max(Fl,sn.g*0.9);if(nn-hn0>0.613*cs*dg&&sn.g>0.3&&frac(sin(dot(mid*0.7+tq*1.13,float2(17.3,61.9)))*43758.5453)<0.4*scd*(i>=4?0.7:1.0))Fs=max(Fs,sn.g*0.995);'), ('float Fl=0.0;', 'float Fl=0.0;float Fs=0.0;float tq=floor(T*120.0)+UP*0.37;'), ('float fl=Bd/scd;', 'float fl=Bd/scd;fl=max(fl,Fs*3.0);'), ('max(min(saturate(iS/scd*0.6*(0.15+1.7*lob)),Fin*0.98),Fl));', 'max(max(min(saturate(iS/scd*0.6*(0.15+1.7*lob)),Fin*0.98),Fl),Fs*saturate((lob-0.25)*4.0)));')]
NEARR=[('c*=1.0-clamp(lap*14.0,-0.10,0.10)*(0.3+0.7*m)*inn;', 'c*=1.0-clamp(lap*5.0,-0.04,0.04)*(0.3+0.7*m)*wsim;'), ('c*=lerp(float3(1,1,1),float3(0.90,0.88,0.85),saturate(tk.g)*0.8*(1.0-wsim));', 'c*=lerp(float3(1,1,1),float3(0.84,0.80,0.75),saturate(tk.g)*(1.0-wsim));'), ('float3 c=Cb*lerp(float3(1,1,1),float3(0.95,0.93,0.91),f*dpt*0.7);', 'float3 c=Cb*lerp(float3(1,1,1),float3(0.84,0.80,0.75),dpt*wsim);')]
WPOR=[('float s=Texture2DSampleLevel(P,PSampler,frac(q/Wd),0).r*inn;', 'float s=Texture2DSampleLevel(P,PSampler,frac(q/Wd),0).r*inn*(1.0-smoothstep(Wd*0.5-2500.0,Wd*0.5-300.0,max(abs(q.x-CX),abs(q.y-CY))));')]
NRMR=[('float m=smoothstep(0.0,0.45,abs(SD(q).b))*inn;', 'float efw=(1.0-smoothstep(Wd*0.5-2500.0,Wd*0.5-300.0,max(abs(q.x-CX),abs(q.y-CY))));gx*=efw;gy*=efw;float m=smoothstep(0.0,0.45,abs(SD(q).b))*inn;')]
FARR=[('return c*lerp(float3(1,1,1),float3(0.90,0.88,0.85),saturate(tk.g)*0.8);', 'return c*lerp(float3(1,1,1),float3(0.84,0.80,0.75),saturate(tk.g));')]
import json
BK=os.path.join(os.path.dirname(OUT),"sand9_backup.json")
def cfind(m,desc):
    r=[e for e in walk(m) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))==desc]
    return r[0] if r else None
def stats(m,tag):
    try:
        st=MEL.get_statistics(m);log(f"{tag} compile stats ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
        if st.num_pixel_shader_instructions<=0:log(f"{tag} DID NOT COMPILE - open it and send me the error")
    except Exception as ex:log(f"{tag} stats {ex}")
SM=EAL.load_asset(M+"/M_CV_ScrapeSim");NM=EAL.load_asset(M+"/M_CV_SandNear");FM=EAL.load_asset(M+"/M_CV_Sand")
T=[(SM,"ScrapeSim2",SIMR),(NM,"ScrapeTint",NEARR),(NM,"ScrapeWPO",WPOR),(NM,"ScrapeNormal",NRMR),(FM,"TrackTint",FARR)]
if STEP=="restore":
    if not os.path.exists(BK):log("no backup");wd();raise SystemExit
    b=json.load(open(BK))
    for m,d,_ in T:
        e=cfind(m,d)
        if e and d in b:m.modify();e.set_editor_property("code",b[d]);MEL.recompile_material(m);stats(m,d);log(f"restored {d} saved {EAL.save_loaded_asset(m)}")
    log("SAND9 RESTORE DONE");wd();raise SystemExit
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
log("RTs cleared");log("SAND9 APPLY DONE" if allok else "SAND9 PARTIAL - send me the log");wd()
