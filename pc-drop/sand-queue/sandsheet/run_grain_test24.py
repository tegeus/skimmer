import os, unreal
P=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","sandsheet","build_grain_test4.py")
G=dict(__name__="__main__",MODE4=True,MODE5=True,MODE6=True,MODE7=True,MODE8=True,MODE10=True,PLUME=True,PLUMEKINDS=('clod',),SHEET2=True,CLOD2=True,WETKILL=True,GRAIN3=True,GRAIN4=True,GRAIN5=True,DUST6=True,DUST7=True,IMPACT=True,EMIT=("Wake","WakeClumps","Dig","DigClumps"),PLUMECOL={"sheet":(0.58,0.44,0.29,0.38),"clod":(0.30,0.21,0.12,1.0)},DUSTA=0.2,NN_OVERRIDE="NS_CV_SandGrainTest24",LOGNAME="build_grain_test24.txt")
exec(compile(open(P,encoding="utf-8").read(),P,"exec"),G)
