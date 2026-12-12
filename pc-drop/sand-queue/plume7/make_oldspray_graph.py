import sys, os, json
sys.argv=[sys.argv[0],sys.argv[1],"/tmp/_x"];os.makedirs("/tmp/_x",exist_ok=True)
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","sanddry","make_sanddry_graphs.py")).read()
src=src[:src.index("# ---- B:")]
exec(src)
O=os.path.dirname(os.path.abspath(__file__))
fresh()
gs=getsp("OldSpray",0,0)
lt=M("Less_DoubleDouble",0,250,[("A","d"),("B","d","0.5")],[("ReturnValue","b")]);link(gs["ReturnValue"],lt["A"])
b=br(300,0);link(lt["ReturnValue"],b["Condition"]);G["chain"](gs,b)
h,l=hide_die(600,-150);link(b["then"],h["execute"])
emit(os.path.join(O,"oldspray_gate_graph.txt"),1400)
json.dump({"paste_into":"/Game/CobraVanguard/Blueprints/BP_CV_SandSprayPuff EventGraph","file":"oldspray_gate_graph.txt",
 "break":[["<sanddry gate branch, pasted as K2Node_IfThenElse_1302>","else","K2Node_CallFunction_952","execute"]],
 "links":[["<sanddry gate branch, pasted as K2Node_IfThenElse_1302>","else",gs.name,"execute"],[b.name,"else","K2Node_CallFunction_952","execute"]]},
 open(os.path.join(O,"oldspray_links.json"),"w"),indent=1)
print("ok",gs.name,b.name)
