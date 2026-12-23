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
g1=getsp("WingX",0,0);g2=getsp("WingY",300,0)
p1=mset("WingPX",g1["ReturnValue"],600,0);p2=mset("WingPY",g2["ReturnValue"],900,0)
G["chain"](g1,g2,p1,p2)
emit(os.path.join(O,"wingprev_graph.txt"),1500)
json.dump({"paste_into":"/Game/CobraVanguard/Blueprints/BP_CobraVanguard EventGraph","file":"wingprev_graph.txt",
 "insert_after":"the last DrawMaterialToRenderTarget of the scrape tick chain (draws MI_CV_ScrapeSimB into RT_CV_Scrape0)",
 "break":[["<LAST_DRAW>","then","<NEXT>","execute"]],
 "links":[["<LAST_DRAW>","then",g1.name,"execute"],[p2.name,"then","<NEXT>","execute"]]},open(os.path.join(O,"wingprev_links.json"),"w"),indent=1)
print(g1.name,p2.name,len(G["NODES"]))
