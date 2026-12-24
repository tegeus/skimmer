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
a=draw("RT_CV_Track1","MI_CV_TrackA",0,0);b=draw("RT_CV_Track0","MI_CV_TrackB",300,0)
gs=[getsp(n,600+300*k,0) for k,n in enumerate(("ShipX","ShipY","ShipVX","ShipVY"))]
ps=[mset(n,g["ReturnValue"],1800+300*k,0) for k,(n,g) in enumerate(zip(("TrkSX","TrkSY","TrkVX","TrkVY"),gs))]
G["chain"](a,b,*gs,*ps)
emit(os.path.join(O,"track_graph.txt"),1700)
json.dump({"paste_into":"/Game/CobraVanguard/Blueprints/BP_CobraVanguard EventGraph","file":"track_graph.txt",
 "insert_after":"the Set SimDT node added by slide4b (end of the scrape tick chain)",
 "break":[["<SET_SIMDT>","then","<NEXT>","execute"]],
 "links":[["<SET_SIMDT>","then",a.name,"execute"],[ps[-1].name,"then","<NEXT>","execute"]]},open(os.path.join(O,"track_links.json"),"w"),indent=1)
print(a.name,ps[-1].name,len(G["NODES"]))
