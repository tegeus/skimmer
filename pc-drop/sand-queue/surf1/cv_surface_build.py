import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3;F4=unreal.CustomMaterialOutputType.CMOT_FLOAT4
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_surf1.txt")
L=[]
def log(m):unreal.log("[CobraVanguard] SURF1 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SURF1 stop Play first");raise SystemExit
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
def outname(m,p):
    try:return str(MEL.get_material_property_input_node_output_name(m,p) or "")
    except Exception:return ""
mpc=EAL.load_asset(M+"/MPC_CV")
a=list(mpc.get_editor_property("scalar_parameters"))
if not any(str(p.get_editor_property("parameter_name"))=="TileVariants" for p in a):
    p=unreal.CollectionScalarParameter();p.set_editor_property("parameter_name","TileVariants");p.set_editor_property("default_value",0.0);a.append(p)
    mpc.modify();mpc.set_editor_property("scalar_parameters",a);log(f"mpc TileVariants added saved {EAL.save_loaded_asset(mpc)}")
else:log("mpc TileVariants exists")
def mpin(m,name,x,y):
    c=node(m,unreal.MaterialExpressionCollectionParameter,x,y);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",name)
    v=node(m,unreal.MaterialExpressionAdd,x+200,y,const_b=0.0);MEL.connect_material_expressions(c,"",v,"A");return v
TP=R+"/Textures/T_CV_SurfaceAtlas"
if not EAL.does_asset_exist(TP):
    t=unreal.AssetImportTask();t.set_editor_property("filename",os.path.join(HERE,"T_CV_SurfaceAtlas.png"));t.set_editor_property("destination_path",R+"/Textures")
    t.set_editor_property("automated",True);t.set_editor_property("save",False);t.set_editor_property("replace_existing",True)
    AT.import_asset_tasks([t])
TX=EAL.load_asset(TP);log(f"atlas {TX.get_path_name() if TX else None}")
if TX is None:wd();raise SystemExit
TX.modify()
for k,v in (("srgb",False),("compression_settings",unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP),("filter",unreal.TextureFilter.TF_BILINEAR),("address_x",unreal.TextureAddress.TA_CLAMP),("address_y",unreal.TextureAddress.TA_CLAMP)):ts(TX,k,v)
log(f"atlas saved {EAL.save_loaded_asset(TX)} size {TX.blueprint_get_size_x()}x{TX.blueprint_get_size_y()}")
MASK="""float T=204800.0;float2 tc=floor(WP.xy/T+0.5);float2 Lc=WP.xy-tc*T;
int ix=(int)(tc.x-5.0*floor(tc.x/5.0));int iy=(int)(tc.y-5.0*floor(tc.y/5.0));
const int MPV[25]={0,1,2,1,3, 2,3,0,2,1, 1,0,3,1,2, 3,2,1,0,1, 1,3,2,3,0};
float vi=(float)MPV[clamp(iy,0,4)*5+clamp(ix,0,4)];
float2 m=Texture2DSampleLevel(Mk,MkSampler,float2((clamp(Lc.x/T+0.5,0.001,0.999)+vi)*0.25,Lc.y/T+0.5),0).rg*saturate(ON);
float gr=smoothstep(0.05,0.6,m.r);float sl=smoothstep(0.05,0.6,m.g);
float s=vi>2.5?26.0:9.0;float2 q=WP.xy/s;float2 ip=floor(q);float2 fp=q-ip;float d1=8.0;float2 cid=float2(0,0);float2 cr=float2(0,0);
for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){float2 g=float2(i,j);float2 h=frac(sin(float2(dot(ip+g,float2(127.1,311.7)),dot(ip+g,float2(269.5,183.3))))*43758.5453);float2 r=g+0.15+0.7*h-fp;float d=dot(r,r);if(d<d1){d1=d;cid=ip+g;cr=r;}}
float rn=frac(sin(dot(cid,float2(41.3,289.1)))*15731.7);float rn2=frac(rn*91.7+0.31);
float cov=smoothstep(0.15,0.9,m.r);
float stone=(1.0-smoothstep(0.2,0.34,sqrt(d1)*(0.85+0.4*rn)))*step(rn2,0.25+0.7*cov);
float fw=max(length(ddx(WP.xy)),length(ddy(WP.xy)));float df=1.0-smoothstep(s*0.15,s*0.7,fw);
"""
MIX=MASK+"""if(gr+sl<0.001)return float4(Cb,Rb);
float3 sc=lerp(float3(0.12,0.085,0.065),float3(0.40,0.29,0.20),rn);if(vi>2.5)sc*=float3(1.08,0.95,0.88);
float3 mx=lerp(Cb,float3(0.50,0.40,0.30),0.6);
float3 avg=lerp(mx,float3(0.25,0.18,0.13),0.55*(0.25+0.7*cov));
float3 det=lerp(mx,sc,stone);
float3 gc=lerp(avg,det,df);float grr=lerp(0.9,lerp(0.9,0.55,stone),df);
float3 c=lerp(Cb,gc,gr);float rr=lerp(Rb,grr,gr);
float2 q2=WP.xy/70.0;float2 i2=floor(q2);float2 f2=q2-i2;float e1=8.0;float e2=8.0;
for(int jj=-1;jj<=1;jj++)for(int ii=-1;ii<=1;ii++){float2 g=float2(ii,jj);float2 h=frac(sin(float2(dot(i2+g,float2(127.1,311.7)),dot(i2+g,float2(269.5,183.3))))*43758.5453);float d=length(g+h-f2);if(d<e1){e2=e1;e1=d;}else if(d<e2)e2=d;}
float fw2=fw/70.0;float ck=(1.0-smoothstep(0.02,0.05+fw2,e2-e1))*(1.0-smoothstep(0.02,0.12,fw2));
float3 st=float3(0.70,0.64,0.55)*(0.93+0.07*sin(e1*9.0))*(1.0+0.08*smoothstep(0.08,0.2,e2-e1));
st=lerp(st,float3(0.36,0.31,0.26),ck*0.85);
c=lerp(c,st,sl);rr=lerp(rr,0.95,sl);
return float4(c,rr);"""
NRM=MASK+"""float3 nb=normalize(Nb);float2 dl=-cr*1.6*stone*df*gr;
if(TS>0.5){float3 nw=mul(nb,(float3x3)Parameters.TangentToWorld);nw=normalize(nw+float3(dl,0));return normalize(mul((float3x3)Parameters.TangentToWorld,nw));}
return normalize(nb+float3(dl,0));"""
def patch(path):
    m=EAL.load_asset(path)
    if m is None:log(f"{path} missing");return
    have={str(e.get_editor_property("description")):e for e in walk(m) if isinstance(e,unreal.MaterialExpressionCustom)}
    if "SurfMix" in have:
        have["SurfMix"].set_editor_property("code",MIX)
        if "SurfNormal" in have:have["SurfNormal"].set_editor_property("code",NRM)
        log(f"{m.get_name()} code updated")
    else:
        m.modify()
        tx=node(m,unreal.MaterialExpressionTextureObject,-4200,-2400,texture=TX);ts(tx,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        wp=node(m,unreal.MaterialExpressionWorldPosition,-4200,-2300)
        on=mpin(m,"TileVariants",-4400,-2200)
        b0=MEL.get_material_property_input_node(m,MP.MP_BASE_COLOR);b0o=outname(m,MP.MP_BASE_COLOR)
        r0=MEL.get_material_property_input_node(m,MP.MP_ROUGHNESS);r0o=outname(m,MP.MP_ROUGHNESS)
        n0=MEL.get_material_property_input_node(m,MP.MP_NORMAL);n0o=outname(m,MP.MP_NORMAL)
        log(f"{m.get_name()} base {b0}:{b0o} rough {r0}:{r0o} normal {n0}:{n0o} tangent {m.get_editor_property('tangent_space_normal')}")
        if b0 is None:log("no base colour - skipped");return
        if r0 is None:r0=node(m,unreal.MaterialExpressionConstant,-4200,-2000,r=0.5);r0o=""
        cm=cust(m,MIX,["Cb","Rb","WP","Mk","ON"],-3600,-2300,"SurfMix",F4)
        for src,o,pin in ((b0,b0o,"Cb"),(r0,r0o,"Rb"),(wp,"","WP"),(tx,"","Mk"),(on,"","ON")):log(f"  mix {pin} {MEL.connect_material_expressions(src,o,cm,pin)}")
        rgb=node(m,unreal.MaterialExpressionComponentMask,-3300,-2350,r=True,g=True,b=True,a=False)
        al=node(m,unreal.MaterialExpressionComponentMask,-3300,-2200,r=False,g=False,b=False,a=True)
        MEL.connect_material_expressions(cm,"",rgb,"");MEL.connect_material_expressions(cm,"",al,"")
        log(f"  base wired {MEL.connect_material_property(rgb,'',MP.MP_BASE_COLOR)} rough wired {MEL.connect_material_property(al,'',MP.MP_ROUGHNESS)}")
        tsn=1.0 if m.get_editor_property("tangent_space_normal") else 0.0
        if n0 is None:n0=node(m,unreal.MaterialExpressionConstant3Vector,-4200,-1800,constant=unreal.LinearColor(0,0,1,0));n0o=""
        cn=cust(m,NRM,["Nb","WP","Mk","ON","TS"],-3600,-1900,"SurfNormal",F3)
        for src,o,pin in ((n0,n0o,"Nb"),(wp,"","WP"),(tx,"","Mk"),(on,"","ON")):log(f"  nrm {pin} {MEL.connect_material_expressions(src,o,cn,pin)}")
        MEL.connect_material_expressions(node(m,unreal.MaterialExpressionConstant,-4200,-1700,r=tsn),"",cn,"TS")
        log(f"  normal wired {MEL.connect_material_property(cn,'',MP.MP_NORMAL)}")
    MEL.recompile_material(m);log(f"{m.get_name()} saved {EAL.save_loaded_asset(m)}")
for p in (M+"/M_CV_Sand",M+"/M_CV_SandNear"):patch(p)
log("SURF1 DONE");wd()
