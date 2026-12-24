import sys,types,os,re
LOG=[]
class Obj:
    def __call__(s,*a,**k):return Obj()
    def __init__(s,**k):s.__dict__['p']=dict(k);s.__dict__['nm']=k.get('_name','obj%d'%id(s))
    def get_editor_property(s,k):return s.p.get(k)
    def set_editor_property(s,k,v):s.p[k]=v;return None
    def get_name(s):return s.nm
    def get_path_name(s):return '/Game/'+s.nm
    def modify(s):return True
    def __getattr__(s,k):
        if k.startswith('__'):raise AttributeError(k)
        if k in s.p:return s.p[k]
        return lambda *a,**kw:Obj()
class Expr(Obj):pass
class Mat(Obj):
    def __init__(s,name):super().__init__(_name=name);s.__dict__.update(nodes=[],links={},props={},shading=None)
CLS={}
def mkcls(n):
    if n not in CLS:CLS[n]=type(n,(Expr,),{})
    return CLS[n]
ASSETS={}
class MP:
    MP_BASE_COLOR='MP_BASE_COLOR';MP_NORMAL='MP_NORMAL';MP_EMISSIVE_COLOR='MP_EMISSIVE_COLOR';MP_WORLD_POSITION_OFFSET='MP_WORLD_POSITION_OFFSET';MP_OPACITY_MASK='MP_OPACITY_MASK'
class MEL:
    @staticmethod
    def create_material_expression(m,cls,x=0,y=0):
        e=cls();e.__dict__['nm']=f"{cls.__name__}_{len(m.nodes)}";e.p.setdefault('inputs',[]);m.nodes.append(e);return e
    @staticmethod
    def connect_material_expressions(src,out,dst,pin):
        m=[mm for mm in ASSETS.values() if isinstance(mm,Mat) and dst in mm.nodes]
        if not m or src is None:return False
        m[0].links[(id(dst),pin)]=src;return True
    @staticmethod
    def connect_material_property(src,out,prop):
        m=[mm for mm in ASSETS.values() if isinstance(mm,Mat) and src in mm.nodes]
        if not m:return False
        m[0].props[prop]=src;return True
    @staticmethod
    def get_material_property_input_node(m,prop):return m.props.get(prop)
    @staticmethod
    def get_inputs_for_material_expression(m,e):
        if isinstance(e,mkcls('MaterialExpressionCustom')):
            return [m.links.get((id(e),str(c.get_editor_property('input_name')))) for c in e.get_editor_property('inputs')]
        return [v for (i,p),v in m.links.items() if i==id(e)]
    @staticmethod
    def recompile_material(m):return None
    @staticmethod
    def get_statistics(m):return Obj(num_pixel_shader_instructions=1,num_vertex_shader_instructions=1,num_samplers=1)
    @staticmethod
    def set_material_instance_parent(mi,p):mi.p['parent']=p;return True
    @staticmethod
    def set_material_instance_scalar_parameter_value(mi,n,v):mi.p.setdefault('sc',{})[n]=v;return False
    @staticmethod
    def set_material_instance_texture_parameter_value(mi,n,v):mi.p.setdefault('tx',{})[n]=v;return False
    @staticmethod
    def get_material_instance_scalar_parameter_value(mi,n):return mi.p.get('sc',{}).get(n)
    @staticmethod
    def get_material_instance_texture_parameter_value(mi,n):return mi.p.get('tx',{}).get(n)
    @staticmethod
    def update_material_instance(mi):return None
class EAL:
    @staticmethod
    def load_asset(p):return ASSETS.get(p.split('.')[0])
    @staticmethod
    def does_asset_exist(p):return p.split('.')[0] in ASSETS
    @staticmethod
    def save_loaded_asset(a,*k):return True
class ATools:
    def create_asset(s,name,path,cls,fac):
        a=Mat(name) if getattr(cls,'nm',getattr(cls,'__name__',''))=='Material' else Obj(_name=name);ASSETS[f"{path}/{name}"]=a;return a
class Mod(types.ModuleType):
    def __getattr__(s,k):
        if k in('EditorAssetLibrary',):return EAL
        if k=='MaterialEditingLibrary':return MEL
        if k=='MaterialProperty':return MP
        if k=='AssetToolsHelpers':return Obj(get_asset_tools=lambda:ATools())
        if k.startswith('MaterialExpression'):return mkcls(k)
        if k in('CustomInput','CollectionScalarParameter','LinearColor'):return lambda *a,**kw:Obj()
        if k=='log' or k=='log_error' or k=='log_warning':return lambda m:LOG.append(m)
        if k=='get_editor_subsystem':return lambda c:Obj(get_game_world=lambda:None,get_editor_world=lambda:Obj())
        if k=='Paths':return Obj(convert_relative_path_to_full=lambda p:'/tmp/hl/proj/',project_dir=lambda:'/tmp/hl/proj/')
        return Obj(_name=k)
U=Mod('unreal');sys.modules['unreal']=U
os.makedirs('/tmp/hl/proj/Scripts/claude',exist_ok=True)
def custom(m,desc,code,ins,links=None,out=None):
    e=MEL.create_material_expression(m,mkcls('MaterialExpressionCustom'))
    e.p.update(description=desc,code=code,inputs=[Obj(input_name=i) for i in ins])
    for pin,src in (links or {}).items():m.links[(id(e),pin)]=src
    if out:m.props[out]=e
    return e
def texobj(m,name):
    e=MEL.create_material_expression(m,mkcls('MaterialExpressionTextureObject'));e.p['texture']=Obj(_name=name);return e
def generic(m,n='Const'):return MEL.create_material_expression(m,mkcls('MaterialExpression'+n))
def setup(GSLINE,tint_code,nrm_code,sim_inputs):
    R="/Game/CobraVanguard/Materials"
    mpc=Obj(_name='MPC_CV');mpc.p['scalar_parameters']=[Obj(parameter_name=n,default_value=0.0) for n in ("ScrapeOn","GrooveOn","ShipVX","ShipVY","Thrust","TrailYaw","TrailPressure","WingX","WingY","WingDig","SandDry","WingZ","WingSX","WingFX","WingUZ","SimCX","SimV","OldSpray","OldPlumes","NearDepth","WingPX","WingPY","SimDT","ScrapeDbg")]
    ASSETS[R+"/MPC_CV"]=mpc
    NM=Mat('M_CV_SandNear');ASSETS[R+"/M_CV_SandNear"]=NM
    g=texobj(NM,'T_CV_GroundFineAtlas')
    np_=custom(NM,'NearPatch',"float x=0;\n"+GSLINE+"\nreturn W;",["W","G"],{"G":g})
    wpo=custom(NM,'ScrapeWPO',"return W;",["W","WP","P","CX","CY","SO"],{"W":np_},MP.MP_WORLD_POSITION_OFFSET)
    gn=custom(NM,'NearGroundNormal',"return float3(0,0,1);",["WP","G"],{"G":g})
    nb=generic(NM,'Constant3Vector')
    p=texobj(NM,'RT_CV_Scrape0')
    nn=custom(NM,'ScrapeNormal',nrm_code,["Nb","WP","P","CX","CY","SO","TS","Ng"],{"Nb":nb,"P":p,"Ng":gn},MP.MP_NORMAL)
    cb=custom(NM,'SurfMix',"return float3(1,1,1);",[])
    tn=custom(NM,'ScrapeTint',tint_code,["Cb","WP","P","CX","CY","SO","T","DBG","DTV","Ng"],{"Cb":cb,"P":p,"Ng":gn},MP.MP_BASE_COLOR)
    SM=Mat('M_CV_ScrapeSim');ASSETS[R+"/M_CV_ScrapeSim"]=SM
    srcs={k:generic(SM,'Add') for k in sim_inputs}
    custom(SM,'ScrapeSim2',"return 0;",sim_inputs,srcs,MP.MP_EMISSIVE_COLOR)
    srcs['G'].p['texture']=Obj(_name='T_CV_GroundFineAtlas')
    S2=Mat('M_CV_Sand');ASSETS[R+"/M_CV_Sand"]=S2
    custom(S2,'SurfMix',"return 1;",[],{},MP.MP_BASE_COLOR)
    for i in (0,1):ASSETS[R+f"/RT_CV_Scrape{i}"]=Obj(_name=f'RT_CV_Scrape{i}')
    return NM,SM,S2
def customs(m):return [e for e in m.nodes if isinstance(e,mkcls('MaterialExpressionCustom'))]
def wiring_report(m):
    out=[]
    for e in customs(m):
        d=e.get_editor_property('description');code=str(e.get_editor_property('code'))
        ins=[str(c.get_editor_property('input_name')) for c in e.get_editor_property('inputs')]
        for i in ins:
            con=m.links.get((id(e),i)) is not None
            used=re.search(r'\b'+re.escape(i)+r'\b',code) is not None
            if not con or not used:out.append(f"{m.nm}/{d}: input {i} connected={con} used_in_code={used}")
        live=any(v is e for v in m.props.values()) or any(v is e for v in m.links.values())
        if not live:out.append(f"{m.nm}/{d}: NODE NOT CONNECTED to anything")
    return out
