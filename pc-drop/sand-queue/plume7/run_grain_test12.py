import os, unreal
P=os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),"Scripts","claude","build_grain_test3.py")
G=dict(__name__="__main__",MODE4=True,MODE5=True,MODE6=True,MODE7=True,MODE8=True,MODE10=True,PLUME=True,PLUMEKINDS=('sheet','clod'),DUSTA=0.2,NN_OVERRIDE="NS_CV_SandGrainTest12",LOGNAME="build_grain_test12.txt")
exec(compile(open(P,encoding="utf-8").read(),P,"exec"),G)
