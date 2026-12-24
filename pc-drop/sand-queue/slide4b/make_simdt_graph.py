import sys, os, json
U=sys.argv[1];O=os.path.dirname(os.path.abspath(__file__));D0=O
sys.argv=[sys.argv[0],U,"/tmp/_x"];os.makedirs("/tmp/_x",exist_ok=True)
src=open(os.path.join(D0,"..","sanddry","make_sanddry_graphs.py")).read();src=src[:src.index("# ---- B:")]
exec(src)
O=os.path.dirname(os.path.abspath(__file__))
fresh()
R="/Game/CobraVanguard/Materials"
def mset(name,pin,x,y):
    n=G["lib_call"](G["MATLIB"],"SetScalarParameterValue",x,y,pure=False)
    n.pin("WorldContextObject",False,"object",subobj=OBJ(),hidden=True)
    n.pin("Collection",False,"object",subobj=G["CLS"]("/Script/Engine.MaterialParameterCollection"),defobj=G["MPC"])
    n.pin("ParameterName",False,"name",default=name);n.pin("ParameterValue",False,"real",sub="float",default="0.0")
    link(pin,n["ParameterValue"]);return n
def draw(rt,mi,x,y):
    n=G["fn"]("/Script/Engine.KismetRenderingLibrary","DrawMaterialToRenderTarget",x,y,pure=False,outs=[])
    G["typed_pin"](n,"WorldContextObject",False,("o",OBJ()),hidden=True)
    n.pin("TextureRenderTarget",False,"object",subobj=G["CLS"]("/Script/Engine.TextureRenderTarget2D"),defobj=f"{R}/{rt}.{rt}")
    n.pin("Material",False,"object",subobj=G["CLS"]("/Script/Engine.MaterialInterface"),defobj=f"{R}/{mi}.{mi}");return n
dts=G["fn"]("/Script/Engine.GameplayStatics","GetWorldDeltaSeconds",0,200,outs=[("ReturnValue","d")])
G["typed_pin"](dts,"WorldContextObject",False,("o",OBJ()),hidden=True)
p1=mset("SimDT",dts["ReturnValue"],300,0)
G["chain"](p1)
emit(os.path.join(O,"simdt_graph.txt"),1600)
json.dump({"paste_into":"/Game/CobraVanguard/Blueprints/BP_CobraVanguard EventGraph","file":"simdt_graph.txt",
 "insert_after":"the Set WingPY node added by scrape6 (end of the scrape tick chain)",
 "break":[["<SET_WINGPY>","then","<NEXT>","execute"]],
 "links":[["<SET_WINGPY>","then",p1.name,"execute"],[p1.name,"then","<NEXT>","execute"]]},open(os.path.join(O,"simdt_links.json"),"w"),indent=1)
print(dts.name,p1.name,len(G["NODES"]))
