import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary;MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_sand9e.txt")
STEP=globals().get("STEP","apply")
L=[]
def log(m):unreal.log("[CobraVanguard] SAND9E "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SAND9E stop Play first");raise SystemExit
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

SIMR=[('float W=25600.0;float cs=25.0;', 'float W=25600.0;float cs=25.0;float SLD=0.0;'), (' float nz=sin(q.x*0.031+sin(q.y*0.027)*2.0)*sin(q.y*0.043+q.x*0.019);', '\n#define VH2(c) frac(sin(dot(c,float2(127.1,311.7)))*43758.5453)\n#define VN2(p) lerp(lerp(VH2(floor(p)),VH2(floor(p)+float2(1,0)),smoothstep(0.0,1.0,frac(p).x)),lerp(VH2(floor(p)+float2(0,1)),VH2(floor(p)+float2(1,1)),smoothstep(0.0,1.0,frac(p).x)),smoothstep(0.0,1.0,frac(p).y))\n float nz=(VN2(q/800.0)+0.5*VN2(q/330.0+float2(5.1,2.3)))/0.75-1.0;'), (' if(s>=-swl-900.0&&s<=900.0){', ' float dmq=1.0-smoothstep(-800.0,-550.0,hn0);\n if(s>=-swl-900.0&&s<=900.0){'), ('float so=max(s,0.0)+max(-swl-s,0.0);float ax=length(float2(xl-c,so/Wb));', 'float so=max(s,0.0)/2.2+max(-swl-s,0.0);float ax=length(float2(xl-c,so/Wb));'), ('tg=max(tg,-0.55*(hh-ax)*Wb*(1.0+0.03*nz))*smoothstep(150.0,-50.0,s);if(tg<-1.0)', 'tg=max(tg,-lerp(0.62,0.9,dmq)*(hh-ax)*Wb*(1.0+0.03*nz))*lerp(uu,1.0,en);if(tg<-1.0)'), ('lerp(max(Te,hn0-nn),Td,fd)', 'lerp(max(Te,hn0-nn),max(Td,hn0-nn),fd)'), ('lerp(max(Te,nn-hn0),Td,fd)', 'lerp(max(Te,nn-hn0),max(Td,nn-hn0),fd)'), ('(1.0-0.92*(1.0-smoothstep(-800.0,-550.0,min(hn0,nn))))', '(1.0-0.5*(1.0-smoothstep(-800.0,-550.0,min(hn0,nn))))'), ('float Td=0.613*cs*(0.96+0.08*vn)*(1.0+0.1*(rl-0.5))*dg;', 'float Td=0.613*cs*(0.96+0.08*vn)*(1.0+0.1*(rl-0.5))*dg*(1.0+0.45*(1.0-smoothstep(-800.0,-550.0,min(hn0,nn))));'), ('if(nn-hn0>0.613*cs&&sn.g>0.55&&', 'if(SLD>0.5&&nn-hn0>0.613*cs&&sn.g>0.55&&'), ('float3 s0=RD(q);float D=s0.r;float F=s0.g;', 'float3 s0=RD(q);float D=s0.r;float F=s0.g;float Dc=1e9;float Db=-1e9;'), ('if(tg<-1.0){if(D>tg)D=tg;F=max(F,saturate(-tg/30.0));}', 'if(tg<-1.0){Dc=min(Dc,tg);F=max(F,saturate(-tg/30.0));}'), ('if(h>0.0&&D>-10.0){D=max(D,h);F=max(F,0.5*bb);}', 'if(h>0.0&&D>-10.0){Db=max(Db,h);F=max(F,0.5*bb);}'), ('if(de<ew){float tg=-dep*smoothstep(ew,ew*0.3,de);if(D>tg)D=tg;', 'if(de<ew){float tg=-dep*smoothstep(ew,ew*0.3,de);Dc=min(Dc,tg);'), ('D=clamp(D-oS+iS,-320.0,160.0);', 'D=clamp(D-oS+iS,-320.0,160.0);D=min(D,Dc);if(D>-10.0)D=max(D,Db);'), ('float s=dot(dxy,u);float l=dot(dxy,nI);', 'float s=dot(dxy,u);float l=dot(dxy,nI);float dpv=-RD(Ap+nI*lerp(0.32,0.5,kb)*Wb).r;float en=dpv>0.3*dmax?1.0:0.0;float uu=saturate((s+swl)/swl);float kk=lerp(1.0,lerp(clamp(dpv/max(dmax,1.0),0.3,2.5),1.0,uu),en);dmax*=kk;Wb*=sqrt(kk);')]
NEARR=[('c*=lerp(float3(1,1,1),float3(0.60,0.54,0.48),saturate(tk.g*1.5)*(1.0-wsim));', 'c*=lerp(float3(1,1,1),float3(0.88,0.86,0.83),saturate(tk.g*1.2)*(1.0-wsim));')]
FARR=[('c*lerp(float3(1,1,1),float3(0.60,0.54,0.48),saturate(tk.g*1.5))', 'c*lerp(float3(1,1,1),float3(0.88,0.86,0.83),saturate(tk.g*1.2))')]
import json
BK=os.path.join(os.path.dirname(OUT),"sand9e_backup.json")
def cfind(m,desc):
    r=[e for e in walk(m) if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))==desc]
    return r[0] if r else None
def stats(m,tag):
    try:
        st=MEL.get_statistics(m);log(f"{tag} compile stats ps {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
        if st.num_pixel_shader_instructions<=0:log(f"{tag} DID NOT COMPILE - open it and send me the error")
    except Exception as ex:log(f"{tag} stats {ex}")
SM=EAL.load_asset(M+"/M_CV_ScrapeSim");NM=EAL.load_asset(M+"/M_CV_SandNear");FM=EAL.load_asset(M+"/M_CV_Sand")
T=[(SM,"ScrapeSim2",SIMR),(NM,"ScrapeTint",NEARR),(FM,"TrackTint",FARR)]
if STEP=="restore":
    if not os.path.exists(BK):log("no backup");wd();raise SystemExit
    b=json.load(open(BK))
    for m,d,_ in T:
        e=cfind(m,d)
        if e and d in b:m.modify();e.set_editor_property("code",b[d]);MEL.recompile_material(m);stats(m,d);log(f"restored {d} saved {EAL.save_loaded_asset(m)}")
    log("SAND9E RESTORE DONE");wd();raise SystemExit
nodes={d:cfind(m,d) for m,d,_ in T}
log("found "+" ".join(f"{d} {e is not None}" for d,e in nodes.items()))
if not os.path.exists(BK):json.dump({d:str(e.get_editor_property("code")) for d,e in nodes.items() if e},open(BK,"w"));log("backup written")
allok=True
for m,d,R in T:
    e=nodes[d]
    if e is None:allok=False;continue
    c=str(e.get_editor_property("code"));n=0
    for a,b in R:
        if b in c and a not in c:n+=1;continue
        if c.count(a)!=1:log(f"{d}: line NOT FOUND: {a[:70]}");allok=False;continue
        c=c.replace(a,b);n+=1
    m.modify();e.set_editor_property("code",c);MEL.recompile_material(m);stats(m,d);log(f"{d}: {n}/{len(R)} edits, saved {EAL.save_loaded_asset(m)}")
_w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for n_ in ("RT_CV_Scrape0","RT_CV_Scrape1","RT_CV_Track0","RT_CV_Track1"):
    rt=EAL.load_asset(M+"/"+n_)
    if rt:unreal.RenderingLibrary.clear_render_target2d(_w,rt,unreal.LinearColor(0,0,0,0))
log("RTs cleared");log("SAND9E APPLY DONE" if allok else "SAND9E PARTIAL - send me the log");wd()
