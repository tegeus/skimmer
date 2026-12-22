import os, unreal
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
AT=unreal.AssetToolsHelpers.get_asset_tools();MP=unreal.MaterialProperty
F3=unreal.CustomMaterialOutputType.CMOT_FLOAT3;F4=unreal.CustomMaterialOutputType.CMOT_FLOAT4
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","diag_surf2.txt")
L=[]
def log(m):unreal.log("[CobraVanguard] SURF2 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SURF2 stop Play first");raise SystemExit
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
MASK="""float T=204800.0;float2 tc=floor(WP.xy/T+0.5);float2 Lc=WP.xy-tc*T;
int ix=(int)(tc.x-5.0*floor(tc.x/5.0));int iy=(int)(tc.y-5.0*floor(tc.y/5.0));
const int MPV[25]={0,1,2,1,3, 2,3,0,2,1, 1,0,3,1,2, 3,2,1,0,1, 1,3,2,3,0};
float vi=(float)MPV[clamp(iy,0,4)*5+clamp(ix,0,4)];
float2 m=Texture2DSampleLevel(Mk,MkSampler,float2((clamp(Lc.x/T+0.5,0.001,0.999)+vi)*0.25,Lc.y/T+0.5),0).rg*saturate(ON);
float gr=smoothstep(0.05,0.6,m.r);float sl=smoothstep(0.05,0.6,m.g);
#define SFH(p) frac(sin(dot((p),float2(127.1,311.7)))*43758.5453)
#define SFV(P,S) (lerp(lerp(SFH(floor((P)/(S))),SFH(floor((P)/(S))+float2(1,0)),smoothstep(0,1,frac((P)/(S)).x)),lerp(SFH(floor((P)/(S))+float2(0,1)),SFH(floor((P)/(S))+float2(1,1)),smoothstep(0,1,frac((P)/(S)).x)),smoothstep(0,1,frac((P)/(S)).y)))
float nz=0.6*SFV(WP.xy,300.0)+0.4*SFV(WP.xy,1100.0);
float s=vi>2.5?26.0:9.0;float2 q=WP.xy/s;float2 ip=floor(q);float2 fp=q-ip;float d1=8.0;float2 cid=float2(0,0);float2 cr=float2(0,0);
for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){float2 g=float2(i,j);float2 h=frac(sin(float2(dot(ip+g,float2(127.1,311.7)),dot(ip+g,float2(269.5,183.3))))*43758.5453);float2 r=g+0.15+0.7*h-fp;float d=dot(r,r);if(d<d1){d1=d;cid=ip+g;cr=r;}}
float rn=frac(sin(dot(cid,float2(41.3,289.1)))*15731.7);float rn2=frac(rn*91.7+0.31);
float cov=saturate(smoothstep(0.15,0.9,m.r)*(0.65+0.7*nz));
float stone=(1.0-smoothstep(0.2,0.34,sqrt(d1)*(0.85+0.4*rn)))*step(rn2,0.3+0.65*cov);
float fw=max(length(ddx(WP.xy)),length(ddy(WP.xy)));float df=1.0-smoothstep(s*0.25,s*1.0,fw);
"""
MIX=MASK+"""if(ON>1.5&&ON<2.5)return float4(m.r,m.g,0.0,1.0);
if(ON>2.5&&ON<3.5)return float4(gr,sl,df,1.0);
if(gr+sl<0.001)return float4(Cb,Rb);
float3 sc=lerp(float3(0.025,0.018,0.014),float3(0.16,0.10,0.065),rn*rn);if(vi>2.5)sc*=float3(1.15,0.9,0.8);
float3 mx=lerp(Cb*0.8,float3(0.24,0.17,0.11),0.5);
float3 avg=lerp(mx,float3(0.06,0.042,0.032),0.8*cov);
float3 det=lerp(mx,sc,stone);
float3 gc=lerp(avg,det,df);float grr=lerp(0.8,lerp(0.88,0.5,stone),df);
float3 c=lerp(Cb,gc,gr);float rr=lerp(Rb,grr,gr);
float2 q2=WP.xy/70.0;float2 i2=floor(q2);float2 f2=q2-i2;float e1=8.0;float e2=8.0;
for(int jj=-1;jj<=1;jj++)for(int ii=-1;ii<=1;ii++){float2 g=float2(ii,jj);float2 h=frac(sin(float2(dot(i2+g,float2(127.1,311.7)),dot(i2+g,float2(269.5,183.3))))*43758.5453);float d=length(g+h-f2);if(d<e1){e2=e1;e1=d;}else if(d<e2)e2=d;}
float fw2=fw/70.0;float ck=(1.0-smoothstep(0.02,0.05+fw2,e2-e1))*(1.0-smoothstep(0.02,0.15,fw2));
float3 st=float3(0.50,0.44,0.35)*(0.92+0.08*sin(e1*9.0))*(0.9+0.2*nz);
st=lerp(st,float3(0.10,0.085,0.07),ck*0.85);
c=lerp(c,st,sl);rr=lerp(rr,0.95,sl);
return float4(c,rr);"""
NRM=MASK+"""float3 nb=normalize(Nb);float3 ng=normalize(Ng);float2 dl=-cr*1.6*stone*df*gr;
if(TS>0.5){float3 nw=mul(nb,(float3x3)Parameters.TangentToWorld);nw=normalize(lerp(nw,ng,saturate(gr*0.85+sl*0.9)));nw=normalize(nw+float3(dl,0));return normalize(mul((float3x3)Parameters.TangentToWorld,nw));}
float3 n=normalize(lerp(nb,ng,saturate(gr*0.85+sl*0.9)));return normalize(n+float3(dl,0));"""
TX=EAL.load_asset(R+"/Textures/T_CV_SurfaceAtlas");log(f"atlas {TX.get_path_name() if TX else None}")
mpc=EAL.load_asset(M+"/MPC_CV")
def mpin(m,name,x,y):
    c=node(m,unreal.MaterialExpressionCollectionParameter,x,y);c.set_editor_property("collection",mpc);c.set_editor_property("parameter_name",name)
    v=node(m,unreal.MaterialExpressionAdd,x+200,y,const_b=0.0);MEL.connect_material_expressions(c,"",v,"A");return v
def patch(path):
    m=EAL.load_asset(path)
    if m is None:log(f"{path} missing");return
    ex=walk(m);have={str(e.get_editor_property("description")):e for e in ex if isinstance(e,unreal.MaterialExpressionCustom)}
    if "SurfMix" not in have:log(f"{m.get_name()} has no SurfMix - run surf1 first");return
    m.modify();have["SurfMix"].set_editor_property("code",MIX);log(f"{m.get_name()} SurfMix code updated")
    if "SurfNormal2" in have:have["SurfNormal2"].set_editor_property("code",NRM);log(f"{m.get_name()} SurfNormal2 code updated")
    elif "SurfNormal" in have:
        old=have["SurfNormal"];ins=MEL.get_inputs_for_material_expression(m,old);nb=ins[0] if ins else None
        log(f"{m.get_name()} old normal Nb source {nb}")
        ng=have.get("NearGroundNormal")
        if ng is None:ng=node(m,unreal.MaterialExpressionVertexNormalWS,-4200,-1600);log("  Ng = VertexNormalWS")
        else:log("  Ng = NearGroundNormal")
        wp=node(m,unreal.MaterialExpressionWorldPosition,-4200,-1500)
        tx=node(m,unreal.MaterialExpressionTextureObject,-4200,-1400,texture=TX);ts(tx,"sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        on=mpin(m,"TileVariants",-4400,-1300)
        tsn=1.0 if m.get_editor_property("tangent_space_normal") else 0.0
        cn=cust(m,NRM,["Nb","Ng","WP","Mk","ON","TS"],-3600,-1500,"SurfNormal2",F3)
        for src,pin in ((nb,"Nb"),(ng,"Ng"),(wp,"WP"),(tx,"Mk"),(on,"ON")):log(f"  nrm2 {pin} {MEL.connect_material_expressions(src,'',cn,pin) if src else 'NO SOURCE'}")
        MEL.connect_material_expressions(node(m,unreal.MaterialExpressionConstant,-4200,-1200,r=tsn),"",cn,"TS")
        log(f"  normal2 wired {MEL.connect_material_property(cn,'',MP.MP_NORMAL)}")
        try:MEL.delete_material_expression(m,old);log("  old SurfNormal deleted")
        except Exception as e:log(f"  delete old {e}")
    else:log(f"{m.get_name()} no SurfNormal found")
    MEL.recompile_material(m);log(f"{m.get_name()} saved {EAL.save_loaded_asset(m)}")
for p in (M+"/M_CV_Sand",M+"/M_CV_SandNear"):patch(p)
log("SURF2 DONE");wd()
