import os, unreal
P=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","p17dbg","build_grain_test3.py")
G=dict(__name__="__main__",MODE4=True,MODE5=True,MODE6=True,MODE7=True,MODE8=True,MODE10=True,EMIT=(),PLUME=False,WALL=False,PROBE=True,DUSTA=0.2,DUST6=True,DUST7=True,NN_OVERRIDE="NS_CV_SandDbgB",LOGNAME="build_sanddbgB.txt")
exec(compile(open(P,encoding="utf-8").read(),P,"exec"),G)
