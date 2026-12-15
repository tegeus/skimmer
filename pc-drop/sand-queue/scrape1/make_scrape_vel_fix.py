import sys, os, json
D0=os.path.dirname(os.path.abspath(__file__));U=sys.argv[1]
sys.argv=[sys.argv[0],U,"/tmp/_x"];os.makedirs("/tmp/_x",exist_ok=True)
src=open(os.path.join(D0,"..","sanddry","make_sanddry_graphs.py")).read();src=src[:src.index("# ---- B:")]
exec(src)
fresh()
v=G["vget"]("Velocity","v",0,600)
emit(os.path.join(D0,"scrape_vel_fix_graph.txt"),1520)
json.dump({"paste_into":"/Game/CobraVanguard/Blueprints/BP_CobraVanguard EventGraph","file":"scrape_vel_fix_graph.txt",
 "delete_nodes":["K2Node_CallFunction_1505"],
 "links":[[v.name,"Velocity","K2Node_CallFunction_1506","A"],[v.name,"Velocity","K2Node_CallFunction_1507","A"]]},open(os.path.join(D0,"scrape_vel_fix_links.json"),"w"),indent=1)
print(v.name)
