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
g1=getsp("SimCX",0,0);g2=getsp("SimCY",300,0)
p1=mset("SimPX",g1["ReturnValue"],600,0);p2=mset("SimPY",g2["ReturnValue"],900,0)
loc=G["actor_fn"]("K2_GetActorLocation",0,400,outs=[("ReturnValue","v")])
vel=G["actor_fn"]("GetVelocity",0,600,outs=[("ReturnValue","v")])
sz=M("VSize",250,600,[("A","v")],[("ReturnValue","d")]);link(vel["ReturnValue"],sz["A"])
nv=M("Normal",250,750,[("A","v"),("Tolerance","f","0.0001")],[("ReturnValue","v")]);link(vel["ReturnValue"],nv["A"])
mr=M("MapRangeClamped",450,600,[("Value","d"),("InRangeA","d","0.0"),("InRangeB","d","3000.0"),("OutRangeA","d","0.0"),("OutRangeB","d","6400.0")],[("ReturnValue","d")]);link(sz["ReturnValue"],mr["Value"])
mv=M("Multiply_VectorFloat",650,700,[("A","v"),("B","d")],[("ReturnValue","v")]);link(nv["ReturnValue"],mv["A"]);link(mr["ReturnValue"],mv["B"])
sb=M("Subtract_VectorVector",850,500,[("A","v"),("B","v")],[("ReturnValue","v")]);link(loc["ReturnValue"],sb["A"]);link(mv["ReturnValue"],sb["B"])
bv=M("BreakVector",1050,500,[("InVec","v")],[("X","d"),("Y","d"),("Z","d")]);link(sb["ReturnValue"],bv["InVec"])
c1=mset("SimCX",bv["X"],1200,0);c2=mset("SimCY",bv["Y"],1500,0);sv=mset("SimV",sz["ReturnValue"],1800,0)
d1=draw("RT_CV_Scrape1","MI_CV_ScrapeSimA",2100,0);d2=draw("RT_CV_Scrape0","MI_CV_ScrapeSimB",2400,0)
G["chain"](g1,g2,p1,p2,c1,c2,sv,d1,d2)
emit(os.path.join(O,"scrape_ship_graph.txt"),1500)
json.dump({"paste_into":"/Game/CobraVanguard/Blueprints/BP_CobraVanguard EventGraph","file":"scrape_ship_graph.txt",
 "break":[["K2Node_Event_100","then","K2Node_CallFunction_903","execute"]],
 "links":[["K2Node_Event_100","then",g1.name,"execute"],[d2.name,"then","K2Node_CallFunction_903","execute"]]},open(os.path.join(O,"scrape_links.json"),"w"),indent=1)
print(g1.name,d2.name,len(G["NODES"]))
