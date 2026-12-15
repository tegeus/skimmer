import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();MP=unreal.MaterialProperty
F1=unreal.CustomMaterialOutputType.CMOT_FLOAT1;F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_scrape1.txt")
L=[]
def log(m):unreal.log("[CobraVanguard] SCRAPE1 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SCRAPE1 stop Play first");raise SystemExit
def ts(o,p,v):
    try:o.set_editor_property(p,v);return True
    except Exception as e:log(f"set {p}: {e}");return False
def node(m,c,x,y,**k):
    e=MEL.create_material_expression(m,c,x,y)
    for a,b in k.items():ts(e,a,b)
    return e
def cust(m,code,ins,x,y,d,t):
    n=node(m,unreal.MaterialExpressionCustom,x,y,code=code,description=d,output_type=t);l=[]
    for nm in ins:c=unreal.CustomInput();c.set_editor_property("input_name",nm);l.append(c)
    n.set_editor_property("inputs",l);return n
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
mpc=EAL.load_asset(M+"/MPC_CV")
def mpin(m,name,x,y):
    c=node(m,unreal.MaterialExpressionCollectionParameter,x,y);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",name)
    v=node(m,unreal.MaterialExpressionAdd,x+200,y,const_b=0.0);MEL.connect_material_expressions(c,"",v,"A");return v
# --- MPC
a=list(mpc.get_editor_property("scalar_parameters"));have={str(p.get_editor_property("parameter_name")) for p in a};add=0
for nm,dv in (("SimCX",0.0),("SimCY",0.0),("SimPX",0.0),("SimPY",0.0),("SimV",0.0),("ScrapeOn",1.0),("GrooveOn",0.0)):
    if nm in have:continue
    p=unreal.CollectionScalarParameter();p.set_editor_property("parameter_name",nm);p.set_editor_property("default_value",dv);a.append(p);add+=1
if add:mpc.modify();mpc.set_editor_property("scalar_parameters",a);log(f"mpc +{add} saved {EAL.save_loaded_asset(mpc)} count {len(a)}")
# --- render targets
RTS=[]
for i in (0,1):
    pth=f"{M}/RT_CV_Scrape{i}"
    rt=EAL.load_asset(pth) if EAL.does_asset_exist(pth) else AT.create_asset(f"RT_CV_Scrape{i}",M,unreal.TextureRenderTarget2D,unreal.TextureRenderTargetFactoryNew())
    rt.modify()
    for k,v in (("size_x",1024),("size_y",1024),("render_target_format",unreal.TextureRenderTargetFormat.RTF_RGBA16F),("clear_color",unreal.LinearColor(0,0,0,0)),("address_x",unreal.TextureAddress.TA_WRAP),("address_y",unreal.TextureAddress.TA_WRAP)):ts(rt,k,v)
    log(f"rt{i} saved {EAL.save_loaded_asset(rt)}");RTS.append(rt)
# --- tile period from the live near patch
NM=EAL.load_asset(M+"/M_CV_SandNear");GT,GH=409600.0,0.000244140625
for e in walk(NM):
    if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="NearPatch":
        NPC=str(e.get_editor_property("code"))
        if "409600" not in NPC:GT,GH=204800.0,0.00048828125
        LG=[l for l in NPC.splitlines() if l.startswith("#define GS(")]
        try:
            nms=[str(c.get_editor_property("input_name")) for c in e.get_editor_property("inputs")]
            src=dict(zip(nms,MEL.get_inputs_for_material_expression(NM,e))).get("G")
            if src and src.get_editor_property("texture"):GTEX_LIVE=src.get_editor_property("texture");log(f"NearPatch ground tex {GTEX_LIVE.get_path_name()}")
        except Exception as ex:log(f"near G {ex}")
log(f"tile {GT} half {GH}")
GTEX=EAL.load_asset(M+"/T_CV_GroundFine") if EAL.does_asset_exist(M+"/T_CV_GroundFine") else None
if GTEX is None:
    for d in unreal.EditorAssetLibrary.list_assets(R,recursive=True):
        if d.split(".")[-1]=="T_CV_GroundFine":GTEX=EAL.load_asset(d);break
log(f"ground tex {GTEX.get_path_name() if GTEX else None}")
TRAIL=EAL.load_asset(M+"/RT_CV_SandTrail")
SIM=r"""
float W=25600.0;float cs=25.0;
float2 C=float2(CX,CY);float2 Pc=UP>0.5?float2(PX,PY):C;
float2 base=C-W*0.5;float2 bp=Pc-W*0.5;
float2 q=base+frac((UV*W-base)/W)*W;
#define INW(z,b) (all((z)>=(b))&&all((z)<(b)+W))
#define RD(z) ((INW(z,bp)&&INW(z,base))?Texture2DSampleLevel(P,PSampler,frac((z)/W),0).rgb:float3(0,0,0))
#define GS(z) Texture2DSampleLevel(G,GSampler,frac(float2((z).x/GT+0.5,(z).y/GT+0.5))+GH,0).r
#define NAT(z) (GS(z)+Texture2DSampleLevel(Tr,TrSampler,frac((z)/204800.0),0).r*60.0*DS)
float3 s0=RD(q);float D=s0.r;float F=s0.g;
float2 S=float2(SX,SY);float2 dv=S-C;float dl=length(dv);float2 dir=dl>1.0?dv/dl:float2(1,0);
float mv=smoothstep(150.0,800.0,V);
float p=WD*saturate(DR)*mv;
if(p>2.0){
 float2 r=q-float2(WX,WY);float L=max(V*0.04,30.0);
 float t=dot(r,dir);float lat=abs(dot(r,float2(-dir.y,dir.x)));
 float d=length(r-dir*clamp(t,-L,0.0));
 float hw=clamp(40.0+p*1.2,60.0,300.0);float bw=hw*1.3;
 float nz=frac(sin(dot(floor(q/60.0),float2(12.9898,78.233)))*43758.5453);
 float bump=saturate(1.0-abs(d-hw-bw*0.45)/(bw*0.55));bump=bump*bump*(3.0-2.0*bump);
 bool once=F<0.9;
 if(d<hw){if(once)D=min(D,-0.6*p*smoothstep(hw,hw*0.45,d));F=1.0;}
 else if(d<hw+bw){if(once)D=max(D,0.5*p*bump*(0.7+0.6*nz));F=max(F,bump);}
}
float hn0=NAT(q);float h0=hn0+D;float T0=0.70*cs;float tb=floor(T*30.0);
float oS=0.0;float iS=0.0;
float2 o4[4]={float2(cs,0),float2(-cs,0),float2(0,cs),float2(0,-cs)};
for(int i=0;i<4;i++){
 float2 z=q+o4[i];float3 sn=RD(z);float nn=NAT(z);float hn=nn+sn.r;
 float2 mid=floor((q+o4[i]*0.5)/25.0+0.25);
 float h1=frac(sin(dot(mid+tb*0.37,float2(127.1,311.7)))*43758.5453);
 float vn=frac(sin(dot(floor(mid/6.0),float2(269.5,183.3)))*43758.5453);
 float Te=T0*(0.85+0.3*vn);float k=0.2*(0.35+0.65*h1);
 oS+=k*max(0.0,(h0-hn)-max(Te,hn0-nn));
 iS+=k*max(0.0,(hn-h0)-max(Te,nn-hn0));
}
D=clamp(D-oS+iS,-250.0,250.0);float fl=oS+iS;
F=max(F*0.9985,saturate(fl*0.5));
float2 rs=abs(q-S);float2 rc=abs(q-C);
float fe=min(1.0-smoothstep(15000.0,17000.0,max(rs.x,rs.y)),1.0-smoothstep(W*0.5-1500.0,W*0.5-200.0,max(rc.x,rc.y)));
D*=lerp(0.97,1.0,fe);F*=lerp(0.97,1.0,fe);
return float3(D,F,fl);
"""
try:
    if LG:
        SIM="\n".join(LG[0] if l.startswith("#define GS(") else l for l in SIM.splitlines());log(f"ground macro from NearPatch: {LG[0]}")
    else:log("NearPatch GS macro not found, using GT/GH +y")
except NameError:log("NearPatch not found")
SP=M+"/M_CV_ScrapeSim"
if EAL.does_asset_exist(SP):
    SM=EAL.load_asset(SP);n=0
    for e in walk(SM):
        if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="ScrapeSim":e.set_editor_property("code",SIM);n+=1
    log(f"sim code updated {n}")
    try:
        gl=globals().get("GTEX_LIVE")
        if gl:
            for e in walk(SM):
                if isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="ScrapeSim":
                    nms=[str(c.get_editor_property("input_name")) for c in e.get_editor_property("inputs")]
                    g0=dict(zip(nms,MEL.get_inputs_for_material_expression(SM,e))).get("G")
                    if g0:SM.modify();g0.set_editor_property("texture",gl);log(f"sim ground tex -> {gl.get_path_name()}")
    except Exception as ex:log(f"sim G {ex}")
else:
    SM=AT.create_asset("M_CV_ScrapeSim",M,unreal.Material,unreal.MaterialFactoryNew())
    ts(SM,"shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
    c=cust(SM,SIM,["UV","P","G","Tr","CX","CY","PX","PY","UP","SX","SY","WX","WY","WD","V","T","GT","GH","DS","DR"],-400,0,"ScrapeSim",F3)
    MEL.connect_material_expressions(node(SM,unreal.MaterialExpressionTextureCoordinate,-900,-400),"",c,"UV")
    pt=node(SM,unreal.MaterialExpressionTextureObjectParameter,-900,-300,parameter_name="Prev",texture=RTS[0]);ts(pt,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    MEL.connect_material_expressions(pt,"",c,"P")
    g=node(SM,unreal.MaterialExpressionTextureObject,-900,-200,texture=GTEX);ts(g,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);MEL.connect_material_expressions(g,"",c,"G")
    tr=node(SM,unreal.MaterialExpressionTextureObject,-900,-100,texture=TRAIL);ts(tr,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);MEL.connect_material_expressions(tr,"",c,"Tr")
    MEL.connect_material_expressions(node(SM,unreal.MaterialExpressionScalarParameter,-900,0,parameter_name="UseP",default_value=1.0),"",c,"UP")
    MEL.connect_material_expressions(node(SM,unreal.MaterialExpressionScalarParameter,-900,100,parameter_name="GTile",default_value=GT),"",c,"GT")
    MEL.connect_material_expressions(node(SM,unreal.MaterialExpressionScalarParameter,-900,200,parameter_name="GHalf",default_value=GH),"",c,"GH")
    MEL.connect_material_expressions(node(SM,unreal.MaterialExpressionTime,-900,300),"",c,"T")
    for i,(pin,nm) in enumerate((("CX","SimCX"),("CY","SimCY"),("PX","SimPX"),("PY","SimPY"),("SX","ShipX"),("SY","ShipY"),("WX","WingX"),("WY","WingY"),("WD","WingDig"),("V","SimV"),("DS","NearDepth"),("DR","SandDry"))):
        MEL.connect_material_expressions(mpin(SM,nm,-1400,-600+i*110),"",c,pin)
    MEL.connect_material_property(c,"",MP.MP_EMISSIVE_COLOR)
MEL.recompile_material(SM);log(f"sim saved {EAL.save_loaded_asset(SM)}")
for nm,prev,usep in (("MI_CV_ScrapeSimA",RTS[0],1.0),("MI_CV_ScrapeSimB",RTS[1],0.0)):
    pth=f"{M}/{nm}"
    mi=EAL.load_asset(pth) if EAL.does_asset_exist(pth) else AT.create_asset(nm,M,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    mi.modify();MEL.set_material_instance_parent(mi,SM)
    log(f"{nm} prev {MEL.set_material_instance_texture_parameter_value(mi,'Prev',prev)} usep {MEL.set_material_instance_scalar_parameter_value(mi,'UseP',usep)} gt {MEL.set_material_instance_scalar_parameter_value(mi,'GTile',GT)} gh {MEL.set_material_instance_scalar_parameter_value(mi,'GHalf',GH)}")
    MEL.update_material_instance(mi);log(f"{nm} saved {EAL.save_loaded_asset(mi)}")
# --- near patch display
WIN="float Wd=25600.0;float2 b=float2(CX,CY)-Wd*0.5;float inn=(all(q>=b)&&all(q<b+Wd))?saturate(SO):0.0;\n#define SD(z) Texture2DSampleLevel(P,PSampler,frac((z)/Wd),0)\n"
SWPO="float2 q=(WP+W).xy;\n"+WIN+"return W+float3(0,0,SD(q).r*inn);"
GRAD=WIN+"float e=25.0;float gx=(SD(q+float2(e,0)).r-SD(q-float2(e,0)).r)/(2.0*e)*inn;float gy=(SD(q+float2(0,e)).r-SD(q-float2(0,e)).r)/(2.0*e)*inn;\n"
SNRM="float2 q=WP.xy;\n"+GRAD+"float3 nb=normalize(Nb);\nif(TS>0.5){float3 nw=mul(nb,(float3x3)Parameters.TangentToWorld);nw=normalize(nw+float3(-gx,-gy,0));return normalize(mul((float3x3)Parameters.TangentToWorld,nw));}\nreturn normalize(nb+float3(-gx,-gy,0));"
STNT="float2 q=WP.xy;\n"+GRAD+"""float3 s=SD(q).rgb;float f=s.g*inn;float fl=saturate(s.b*0.8)*inn;
float3 c=Cb*lerp(float3(1,1,1),float3(0.86,0.82,0.78),f*0.75);
float2 g=float2(gx,gy);float2 dd=-g/(length(g)+0.0001);
float st=frac(dot(q,dd)/18.0-T*2.5+sin(dot(q,float2(-dd.y,dd.x))/7.0)*0.6);
float sw=smoothstep(0.0,0.5,st)*smoothstep(1.0,0.5,st);
return c*(1.0+(sw-0.5)*0.22*fl);"""
have={str(e.get_editor_property("description")):e for e in walk(NM) if isinstance(e,unreal.MaterialExpressionCustom)}
if "ScrapeWPO" in have:
    for k,v in (("ScrapeWPO",SWPO),("ScrapeNormal",SNRM),("ScrapeTint",STNT)):
        if k in have:have[k].set_editor_property("code",v)
    log("near display code updated")
else:
    NM.modify()
    ro=node(NM,unreal.MaterialExpressionTextureObject,-3400,-1600,texture=RTS[0]);ts(ro,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    def common(c,x,y):
        MEL.connect_material_expressions(ro,"",c,"P")
        for i,(pin,nm) in enumerate((("CX","SimCX"),("CY","SimCY"),("SO","ScrapeOn"))):MEL.connect_material_expressions(mpin(NM,nm,x,y+i*110),"",c,pin)
    w0=MEL.get_material_property_input_node(NM,MP.MP_WORLD_POSITION_OFFSET);log(f"wpo node {w0.get_editor_property('description') if isinstance(w0,unreal.MaterialExpressionCustom) else w0}")
    wp=node(NM,unreal.MaterialExpressionWorldPosition,-3400,-1500);ts(wp,"world_position_shader_offset",unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    cw=cust(NM,SWPO,["W","WP","P","CX","CY","SO"],-1800,-1500,"ScrapeWPO",F3)
    MEL.connect_material_expressions(w0,"",cw,"W");MEL.connect_material_expressions(wp,"",cw,"WP");common(cw,-2400,-1700)
    log(f"wpo wired {MEL.connect_material_property(cw,'',MP.MP_WORLD_POSITION_OFFSET)}")
    pw=node(NM,unreal.MaterialExpressionWorldPosition,-3400,-1300)
    n0=MEL.get_material_property_input_node(NM,MP.MP_NORMAL);tsn=1.0 if NM.get_editor_property("tangent_space_normal") else 0.0
    log(f"normal node {n0} tangent {tsn}")
    if n0 is None:n0=node(NM,unreal.MaterialExpressionConstant3Vector,-2400,-1300,constant=unreal.LinearColor(0,0,1,0))
    cn=cust(NM,SNRM,["Nb","WP","P","CX","CY","SO","TS"],-1800,-1300,"ScrapeNormal",F3)
    MEL.connect_material_expressions(n0,"",cn,"Nb");MEL.connect_material_expressions(pw,"",cn,"WP");common(cn,-2400,-1250)
    MEL.connect_material_expressions(node(NM,unreal.MaterialExpressionConstant,-2400,-1000,r=tsn),"",cn,"TS")
    log(f"normal wired {MEL.connect_material_property(cn,'',MP.MP_NORMAL)}")
    b0=MEL.get_material_property_input_node(NM,MP.MP_BASE_COLOR);log(f"basecolor node {b0}")
    if b0:
        ct=cust(NM,STNT,["Cb","WP","P","CX","CY","SO","T"],-1800,-1100,"ScrapeTint",F3)
        MEL.connect_material_expressions(b0,"",ct,"Cb");MEL.connect_material_expressions(pw,"",ct,"WP");common(ct,-2400,-900)
        MEL.connect_material_expressions(node(NM,unreal.MaterialExpressionTime,-2400,-600),"",ct,"T")
        log(f"tint wired {MEL.connect_material_property(ct,'',MP.MP_BASE_COLOR)}")
MEL.recompile_material(NM);log(f"near saved {EAL.save_loaded_asset(NM)}")
# --- old groove decals behind a switch (GrooveOn, default 0)
GP=M+"/M_CV_Groove"
if EAL.does_asset_exist(GP):
    GM=EAL.load_asset(GP)
    if any(isinstance(e,unreal.MaterialExpressionCustom) and str(e.get_editor_property("description"))=="GrooveGate" for e in walk(GM)):log("groove gate exists")
    else:
        o=MEL.get_material_property_input_node(GM,MP.MP_OPACITY);log(f"groove opacity node {o}")
        if o:
            GM.modify();gg=cust(GM,"return O*saturate(GO);",["O","GO"],-300,400,"GrooveGate",F1)
            MEL.connect_material_expressions(o,"",gg,"O");MEL.connect_material_expressions(mpin(GM,"GrooveOn",-700,500),"",gg,"GO")
            log(f"groove gate wired {MEL.connect_material_property(gg,'',MP.MP_OPACITY)}")
            MEL.recompile_material(GM);log(f"groove saved {EAL.save_loaded_asset(GM)}")
if globals().get("CLEAR",True):
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for rt in RTS:unreal.RenderingLibrary.clear_render_target2d(w,rt,unreal.LinearColor(0,0,0,0))
    log("rts cleared")
log("SCRAPE1 DONE");wd()
