import os, json, unreal
STEP="apply"
R="/Game/CobraVanguard";M=R+"/Materials";EAL=unreal.EditorAssetLibrary;MEL=unreal.MaterialEditingLibrary
HERE=os.path.dirname(os.path.abspath(__file__))
SD=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude")
OUT=os.path.join(SD,"diag_surf4.txt");BK=os.path.join(SD,"surf4_backup.json")
L=[]
def log(m):unreal.log("[CobraVanguard] SURF4 "+str(m));L.append(str(m))
def wd():open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    unreal.log_error("[CobraVanguard] SURF4 stop Play first");raise SystemExit
OLDMIX="float T=204800.0;float2 tc=floor(WP.xy/T+0.5);float2 Lc=WP.xy-tc*T;\nint ix=(int)(tc.x-5.0*floor(tc.x/5.0));int iy=(int)(tc.y-5.0*floor(tc.y/5.0));\nconst int MPV[25]={0,1,2,1,3, 2,3,0,2,1, 1,0,3,1,2, 3,2,1,0,1, 1,3,2,3,0};\nfloat vi=(float)MPV[clamp(iy,0,4)*5+clamp(ix,0,4)];\nfloat2 m=Texture2DSampleLevel(Mk,MkSampler,float2((clamp(Lc.x/T+0.5,0.001,0.999)+vi)*0.25,Lc.y/T+0.5),0).rg*saturate(ON);\nfloat gr=smoothstep(0.05,0.6,m.r);float sl=smoothstep(0.05,0.6,m.g);\n#define SFH(p) frac(sin(dot((p),float2(127.1,311.7)))*43758.5453)\n#define SFV(P,S) (lerp(lerp(SFH(floor((P)/(S))),SFH(floor((P)/(S))+float2(1,0)),smoothstep(0,1,frac((P)/(S)).x)),lerp(SFH(floor((P)/(S))+float2(0,1)),SFH(floor((P)/(S))+float2(1,1)),smoothstep(0,1,frac((P)/(S)).x)),smoothstep(0,1,frac((P)/(S)).y)))\nfloat nz=0.6*SFV(WP.xy,300.0)+0.4*SFV(WP.xy,1100.0);\nfloat s=vi>2.5?26.0:9.0;float2 q=WP.xy/s;float2 ip=floor(q);float2 fp=q-ip;float d1=8.0;float2 cid=float2(0,0);float2 cr=float2(0,0);\nfor(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){float2 g=float2(i,j);float2 h=frac(sin(float2(dot(ip+g,float2(127.1,311.7)),dot(ip+g,float2(269.5,183.3))))*43758.5453);float2 r=g+0.15+0.7*h-fp;float d=dot(r,r);if(d<d1){d1=d;cid=ip+g;cr=r;}}\nfloat rn=frac(sin(dot(cid,float2(41.3,289.1)))*15731.7);float rn2=frac(rn*91.7+0.31);\nfloat cov=saturate(smoothstep(0.15,0.9,m.r)*(0.65+0.7*nz));\nfloat stone=(1.0-smoothstep(0.2,0.34,sqrt(d1)*(0.85+0.4*rn)))*step(rn2,0.3+0.65*cov);\nfloat fw=max(length(ddx(WP.xy)),length(ddy(WP.xy)));float df=1.0-smoothstep(s*0.25,s*1.0,fw);\nif(ON>1.5&&ON<2.5)return float4(m.r,m.g,0.0,1.0);\nif(ON>2.5&&ON<3.5)return float4(gr,sl,df,1.0);\nif(gr+sl<0.001)return float4(Cb,Rb);\nfloat3 sc=lerp(float3(0.025,0.018,0.014),float3(0.16,0.10,0.065),rn*rn);if(vi>2.5)sc*=float3(1.15,0.9,0.8);\nfloat3 mx=lerp(Cb*0.8,float3(0.24,0.17,0.11),0.5);\nfloat3 avg=lerp(mx,float3(0.06,0.042,0.032),0.8*cov);\nfloat3 det=lerp(mx,sc,stone);\nfloat3 gc=lerp(avg,det,df);float grr=lerp(0.8,lerp(0.88,0.5,stone),df);\nfloat3 c=lerp(Cb,gc,gr);float rr=lerp(Rb,grr,gr);\nfloat2 q2=WP.xy/70.0;float2 i2=floor(q2);float2 f2=q2-i2;float e1=8.0;float e2=8.0;\nfor(int jj=-1;jj<=1;jj++)for(int ii=-1;ii<=1;ii++){float2 g=float2(ii,jj);float2 h=frac(sin(float2(dot(i2+g,float2(127.1,311.7)),dot(i2+g,float2(269.5,183.3))))*43758.5453);float d=length(g+h-f2);if(d<e1){e2=e1;e1=d;}else if(d<e2)e2=d;}\nfloat fw2=fw/70.0;float ck=(1.0-smoothstep(0.02,0.05+fw2,e2-e1))*(1.0-smoothstep(0.02,0.15,fw2));\nfloat3 st=float3(0.50,0.44,0.35)*(0.92+0.08*sin(e1*9.0))*(0.9+0.2*nz);\nst=lerp(st,float3(0.10,0.085,0.07),ck*0.85);\nc=lerp(c,st,sl);rr=lerp(rr,0.95,sl);\nreturn float4(c,rr);"
OLDNRM="float T=204800.0;float2 tc=floor(WP.xy/T+0.5);float2 Lc=WP.xy-tc*T;\nint ix=(int)(tc.x-5.0*floor(tc.x/5.0));int iy=(int)(tc.y-5.0*floor(tc.y/5.0));\nconst int MPV[25]={0,1,2,1,3, 2,3,0,2,1, 1,0,3,1,2, 3,2,1,0,1, 1,3,2,3,0};\nfloat vi=(float)MPV[clamp(iy,0,4)*5+clamp(ix,0,4)];\nfloat2 m=Texture2DSampleLevel(Mk,MkSampler,float2((clamp(Lc.x/T+0.5,0.001,0.999)+vi)*0.25,Lc.y/T+0.5),0).rg*saturate(ON);\nfloat gr=smoothstep(0.05,0.6,m.r);float sl=smoothstep(0.05,0.6,m.g);\n#define SFH(p) frac(sin(dot((p),float2(127.1,311.7)))*43758.5453)\n#define SFV(P,S) (lerp(lerp(SFH(floor((P)/(S))),SFH(floor((P)/(S))+float2(1,0)),smoothstep(0,1,frac((P)/(S)).x)),lerp(SFH(floor((P)/(S))+float2(0,1)),SFH(floor((P)/(S))+float2(1,1)),smoothstep(0,1,frac((P)/(S)).x)),smoothstep(0,1,frac((P)/(S)).y)))\nfloat nz=0.6*SFV(WP.xy,300.0)+0.4*SFV(WP.xy,1100.0);\nfloat s=vi>2.5?26.0:9.0;float2 q=WP.xy/s;float2 ip=floor(q);float2 fp=q-ip;float d1=8.0;float2 cid=float2(0,0);float2 cr=float2(0,0);\nfor(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){float2 g=float2(i,j);float2 h=frac(sin(float2(dot(ip+g,float2(127.1,311.7)),dot(ip+g,float2(269.5,183.3))))*43758.5453);float2 r=g+0.15+0.7*h-fp;float d=dot(r,r);if(d<d1){d1=d;cid=ip+g;cr=r;}}\nfloat rn=frac(sin(dot(cid,float2(41.3,289.1)))*15731.7);float rn2=frac(rn*91.7+0.31);\nfloat cov=saturate(smoothstep(0.15,0.9,m.r)*(0.65+0.7*nz));\nfloat stone=(1.0-smoothstep(0.2,0.34,sqrt(d1)*(0.85+0.4*rn)))*step(rn2,0.3+0.65*cov);\nfloat fw=max(length(ddx(WP.xy)),length(ddy(WP.xy)));float df=1.0-smoothstep(s*0.25,s*1.0,fw);\nfloat3 nb=normalize(Nb);float3 ng=normalize(Ng);float2 dl=-cr*1.6*stone*df*gr;\nif(TS>0.5){float3 nw=mul(nb,(float3x3)Parameters.TangentToWorld);nw=normalize(lerp(nw,ng,saturate(gr*0.85+sl*0.9)));nw=normalize(nw+float3(dl,0));return normalize(mul((float3x3)Parameters.TangentToWorld,nw));}\nfloat3 n=normalize(lerp(nb,ng,saturate(gr*0.85+sl*0.9)));return normalize(n+float3(dl,0));"
MIX="float T=204800.0;float2 tc=floor(WP.xy/T+0.5);float2 Lc=WP.xy-tc*T;\nint ix=(int)(tc.x-5.0*floor(tc.x/5.0));int iy=(int)(tc.y-5.0*floor(tc.y/5.0));\nconst int MPV[25]={0,1,2,1,3, 2,3,0,2,1, 1,0,3,1,2, 3,2,1,0,1, 1,3,2,3,0};\nfloat vi=(float)MPV[clamp(iy,0,4)*5+clamp(ix,0,4)];\nfloat2 m=Texture2DSampleLevel(Mk,MkSampler,float2((clamp(Lc.x/T+0.5,0.001,0.999)+vi)*0.25,Lc.y/T+0.5),0).rg*saturate(ON);\nfloat gr=smoothstep(0.05,0.6,m.r);float sl=smoothstep(0.05,0.6,m.g);\n#define SFH(p) frac(sin(dot((p),float2(127.1,311.7)))*43758.5453)\n#define SFV(P,S) (lerp(lerp(SFH(floor((P)/(S))),SFH(floor((P)/(S))+float2(1,0)),smoothstep(0,1,frac((P)/(S)).x)),lerp(SFH(floor((P)/(S))+float2(0,1)),SFH(floor((P)/(S))+float2(1,1)),smoothstep(0,1,frac((P)/(S)).x)),smoothstep(0,1,frac((P)/(S)).y)))\nfloat nz=0.6*SFV(WP.xy,300.0)+0.4*SFV(WP.xy,1100.0);\nfloat fw=max(length(ddx(WP.xy)),length(ddy(WP.xy)));\nfloat cl=0.55*SFV(WP.xy+float2(37.0,11.0),240.0)+0.3*SFV(WP.xy+float2(5.0,71.0),700.0)+0.15*SFV(WP.xy,90.0);\nfloat tC=vi>2.5?0.0:1.0;\nfloat cov=saturate(smoothstep(0.15,0.9,m.r)*lerp(0.3+0.9*cl,0.65+0.35*cl,tC));\nfloat S0=vi>2.5?1.0:0.5;\nfloat df=1.0-smoothstep(3.0*S0,12.0*S0,fw);\nfloat stone=0.0;float2 tl=float2(0,0);float3 scol=float3(0,0,0);float sr=0.85;\nif(gr>0.001&&df>0.01){\n float2 u1=WP.xy/(200.0*S0);float2 u2=float2(0.799*WP.x-0.602*WP.y,0.602*WP.x+0.799*WP.y)/(143.0*S0)+float2(0.31,0.17);\n float4 a=Texture2DSample(Pb,PbSampler,u1);float4 b=Texture2DSample(Pb,PbSampler,u2);\n float va=saturate((cov*0.62-a.a)*14.0)*saturate(a.b*40.0);float vb=saturate((cov*0.3-b.a)*14.0)*saturate(b.b*40.0);\n float2 ta=a.rg*2.0-1.0;float2 tb=b.rg*2.0-1.0;tb=float2(0.799*tb.x+0.602*tb.y,-0.602*tb.x+0.799*tb.y);\n bool ub=vb*b.b>va*a.b;float v=ub?vb:va;float rk=ub?b.a:a.a;float h=ub?b.b:a.b;tl=(ub?tb:ta)*v;\n float t=frac(rk*13.7+0.11);float j=frac(rk*71.3);\n float3 c0=t<0.4?float3(0.06,0.045,0.033):(t<0.65?float3(0.15,0.082,0.048):(t<0.85?float3(0.21,0.15,0.1):float3(0.13,0.12,0.108)));\n c0*=0.8+0.4*j;float gl=1.0-saturate(h*12.0);\n scol=lerp(c0,float3(0.27,0.195,0.125),0.55*gl);stone=v;sr=t<0.3?0.72:0.82;\n}\nif(ON>1.5&&ON<2.5)return float4(m.r,m.g,0.0,1.0);\nif(ON>2.5&&ON<3.5)return float4(gr,sl,df,1.0);\nif(ON>3.5&&ON<4.5)return float4(stone,cov,0.0,1.0);\nif(gr+sl<0.001)return float4(Cb,Rb);\nfloat3 base=lerp(Cb*0.85,float3(0.24,0.17,0.11),0.45);\nfloat3 avg=lerp(base,float3(0.11,0.078,0.055),0.6*cov);\nfloat3 det=lerp(base,scol,stone);\nfloat3 gc=lerp(avg,det,df);float grr=lerp(0.86,lerp(0.88,sr,stone),df);\nfloat3 c=lerp(Cb,gc,gr);float rr=lerp(Rb,grr,gr);\nfloat2 q2=WP.xy/70.0;float2 i2=floor(q2);float2 f2=q2-i2;float e1=8.0;float e2=8.0;\nfor(int jj=-1;jj<=1;jj++)for(int ii=-1;ii<=1;ii++){float2 g=float2(ii,jj);float2 h=frac(sin(float2(dot(i2+g,float2(127.1,311.7)),dot(i2+g,float2(269.5,183.3))))*43758.5453);float d=length(g+h-f2);if(d<e1){e2=e1;e1=d;}else if(d<e2)e2=d;}\nfloat fw2=fw/70.0;float ck=(1.0-smoothstep(0.02,0.05+fw2,e2-e1))*(1.0-smoothstep(0.02,0.15,fw2));\nfloat3 st=float3(0.50,0.44,0.35)*(0.92+0.08*sin(e1*9.0))*(0.9+0.2*nz);\nst=lerp(st,float3(0.10,0.085,0.07),ck*0.85);\nc=lerp(c,st,sl);rr=lerp(rr,0.95,sl);\nreturn float4(c,rr);"
NRM="float T=204800.0;float2 tc=floor(WP.xy/T+0.5);float2 Lc=WP.xy-tc*T;\nint ix=(int)(tc.x-5.0*floor(tc.x/5.0));int iy=(int)(tc.y-5.0*floor(tc.y/5.0));\nconst int MPV[25]={0,1,2,1,3, 2,3,0,2,1, 1,0,3,1,2, 3,2,1,0,1, 1,3,2,3,0};\nfloat vi=(float)MPV[clamp(iy,0,4)*5+clamp(ix,0,4)];\nfloat2 m=Texture2DSampleLevel(Mk,MkSampler,float2((clamp(Lc.x/T+0.5,0.001,0.999)+vi)*0.25,Lc.y/T+0.5),0).rg*saturate(ON);\nfloat gr=smoothstep(0.05,0.6,m.r);float sl=smoothstep(0.05,0.6,m.g);\n#define SFH(p) frac(sin(dot((p),float2(127.1,311.7)))*43758.5453)\n#define SFV(P,S) (lerp(lerp(SFH(floor((P)/(S))),SFH(floor((P)/(S))+float2(1,0)),smoothstep(0,1,frac((P)/(S)).x)),lerp(SFH(floor((P)/(S))+float2(0,1)),SFH(floor((P)/(S))+float2(1,1)),smoothstep(0,1,frac((P)/(S)).x)),smoothstep(0,1,frac((P)/(S)).y)))\nfloat nz=0.6*SFV(WP.xy,300.0)+0.4*SFV(WP.xy,1100.0);\nfloat fw=max(length(ddx(WP.xy)),length(ddy(WP.xy)));\nfloat cl=0.55*SFV(WP.xy+float2(37.0,11.0),240.0)+0.3*SFV(WP.xy+float2(5.0,71.0),700.0)+0.15*SFV(WP.xy,90.0);\nfloat tC=vi>2.5?0.0:1.0;\nfloat cov=saturate(smoothstep(0.15,0.9,m.r)*lerp(0.3+0.9*cl,0.65+0.35*cl,tC));\nfloat S0=vi>2.5?1.0:0.5;\nfloat df=1.0-smoothstep(3.0*S0,12.0*S0,fw);\nfloat stone=0.0;float2 tl=float2(0,0);float3 scol=float3(0,0,0);float sr=0.85;\nif(gr>0.001&&df>0.01){\n float2 u1=WP.xy/(200.0*S0);float2 u2=float2(0.799*WP.x-0.602*WP.y,0.602*WP.x+0.799*WP.y)/(143.0*S0)+float2(0.31,0.17);\n float4 a=Texture2DSample(Pb,PbSampler,u1);float4 b=Texture2DSample(Pb,PbSampler,u2);\n float va=saturate((cov*0.62-a.a)*14.0)*saturate(a.b*40.0);float vb=saturate((cov*0.3-b.a)*14.0)*saturate(b.b*40.0);\n float2 ta=a.rg*2.0-1.0;float2 tb=b.rg*2.0-1.0;tb=float2(0.799*tb.x+0.602*tb.y,-0.602*tb.x+0.799*tb.y);\n bool ub=vb*b.b>va*a.b;float v=ub?vb:va;float rk=ub?b.a:a.a;float h=ub?b.b:a.b;tl=(ub?tb:ta)*v;\n float t=frac(rk*13.7+0.11);float j=frac(rk*71.3);\n float3 c0=t<0.4?float3(0.06,0.045,0.033):(t<0.65?float3(0.15,0.082,0.048):(t<0.85?float3(0.21,0.15,0.1):float3(0.13,0.12,0.108)));\n c0*=0.8+0.4*j;float gl=1.0-saturate(h*12.0);\n scol=lerp(c0,float3(0.27,0.195,0.125),0.55*gl);stone=v;sr=t<0.3?0.72:0.82;\n}\nfloat3 nb=normalize(Nb);float3 ng=normalize(Ng);float2 dl=tl*0.9*df*gr;\nif(TS>0.5){float3 nw=mul(nb,(float3x3)Parameters.TangentToWorld);nw=normalize(lerp(nw,ng,saturate(gr*0.85+sl*0.9)));nw=normalize(nw+float3(dl,0));return normalize(mul((float3x3)Parameters.TangentToWorld,nw));}\nfloat3 n=normalize(lerp(nb,ng,saturate(gr*0.85+sl*0.9)));return normalize(n+float3(dl,0));"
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
def tex():
    p=R+"/Textures/T_CV_Pebbles";t=EAL.load_asset(p) if EAL.does_asset_exist(p) else None
    if t is None:
        tk=unreal.AssetImportTask();tk.set_editor_property("filename",os.path.join(HERE,"T_CV_Pebbles.png"));tk.set_editor_property("destination_path",R+"/Textures")
        tk.set_editor_property("automated",True);tk.set_editor_property("save",False);tk.set_editor_property("replace_existing",True)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([tk]);t=EAL.load_asset(p)
    t.modify();t.set_editor_property("srgb",False);t.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP)
    t.set_editor_property("address_x",unreal.TextureAddress.TA_WRAP);t.set_editor_property("address_y",unreal.TextureAddress.TA_WRAP)
    t.set_editor_property("mip_gen_settings",unreal.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
    log(f"texture {t.get_path_name()} {t.blueprint_get_size_x() if hasattr(t,'blueprint_get_size_x') else ''} saved {EAL.save_loaded_asset(t,False)}");return t
def addpb(m,n,T):
    ins=list(n.get_editor_property("inputs"));names=[str(i.get_editor_property("input_name")) for i in ins]
    if "Pb" in names:return True
    src=list(MEL.get_inputs_for_material_expression(m,n))
    c=unreal.CustomInput();c.set_editor_property("input_name","Pb");ins.append(c);n.set_editor_property("inputs",ins)
    for nm,s in zip(names,src):
        if s:MEL.connect_material_expressions(s,"",n,nm)
    pos=(n.get_editor_property("material_expression_editor_x")-500,n.get_editor_property("material_expression_editor_y")+300)
    to=MEL.create_material_expression(m,unreal.MaterialExpressionTextureObject,*pos);to.set_editor_property("texture",T);to.set_editor_property("sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    ok=MEL.connect_material_expressions(to,"",n,"Pb")
    after=[x.get_name() if x else None for x in MEL.get_inputs_for_material_expression(m,n)]
    log(f"  {n.get_editor_property('description')} inputs {names}+Pb wired {ok} sources now {after}");return ok
bk=json.load(open(BK)) if os.path.exists(BK) else {}
T=tex() if STEP=="apply" else None
for p in (M+"/M_CV_Sand",M+"/M_CV_SandNear"):
    m=EAL.load_asset(p)
    if m is None:log(f"{p} missing");continue
    have={str(e.get_editor_property("description")):e for e in walk(m) if isinstance(e,unreal.MaterialExpressionCustom)}
    mx=have.get("SurfMix");nr=have.get("SurfNormal2")
    if mx is None or nr is None:log(f"{m.get_name()} SurfMix {mx is not None} SurfNormal2 {nr is not None} - nothing changed");continue
    cm=str(mx.get_editor_property("code"));cn=str(nr.get_editor_property("code"))
    if STEP=="restore":
        if p not in bk:log(f"{m.get_name()} no backup");continue
        m.modify();mx.set_editor_property("code",bk[p]["mix"]);nr.set_editor_property("code",bk[p]["nrm"])
    else:
        if cm not in (OLDMIX,MIX) or cn not in (OLDNRM,NRM):
            log(f"{m.get_name()} live code differs from surf2 (mix {cm==OLDMIX} nrm {cn==OLDNRM}) - STOPPED, nothing changed");continue
        if p not in bk:bk[p]={"mix":cm,"nrm":cn};json.dump(bk,open(BK,"w"))
        m.modify()
        if not(addpb(m,mx,T) and addpb(m,nr,T)):log(f"{m.get_name()} Pb wiring failed - restoring code");mx.set_editor_property("code",cm);nr.set_editor_property("code",cn)
        else:mx.set_editor_property("code",MIX);nr.set_editor_property("code",NRM)
    MEL.recompile_material(m)
    try:st=MEL.get_statistics(m);log(f"{m.get_name()} stats PS {st.num_pixel_shader_instructions} samplers {st.num_samplers}")
    except Exception as e:log(f"stats {e}")
    log(f"{m.get_name()} {STEP} saved {EAL.save_loaded_asset(m,False)}")
log("SURF4 DONE");wd()
