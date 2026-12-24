import sys;sys.path.insert(0,'/tmp/hl');import p9c
s=open('/mnt/project-files/cobra-vanguard/sand/queue/sand9/cv_sand9.py').read()
head=s[:s.index('SIMR=')].replace('SAND9','SAND9B').replace('diag_sand9','diag_sand9b')
body=s[s.index('import json'):].replace('sand9_backup.json','sand9b_backup.json').replace('SAND9','SAND9B')
body=body.replace('SM=EAL.load_asset(M+"/M_CV_ScrapeSim");NM=EAL.load_asset(M+"/M_CV_SandNear");FM=EAL.load_asset(M+"/M_CV_Sand")','SM=EAL.load_asset(M+"/M_CV_ScrapeSim");NM=EAL.load_asset(M+"/M_CV_SandNear");FM=EAL.load_asset(M+"/M_CV_Sand");TM=EAL.load_asset(M+"/M_CV_TrackSim")')
body=body.replace('T=[(SM,"ScrapeSim2",SIMR),(NM,"ScrapeTint",NEARR),(NM,"ScrapeWPO",WPOR),(NM,"ScrapeNormal",NRMR),(FM,"TrackTint",FARR)]','T=[(SM,"ScrapeSim2",SIMR),(NM,"ScrapeTint",NEARR),(NM,"ScrapeWPO",WPOR),(FM,"TrackTint",FARR),(TM,"TrackSim7",TRKR)]')
assert 'TRKR' in body and 'TM=' in body
open('/mnt/project-files/cobra-vanguard/sand/queue/sand9b/cv_sand9b.py','w').write(head+"SIMR="+repr(p9c.R)+"\nNEARR="+repr(p9c.NEAR)+"\nWPOR="+repr(p9c.WPO)+"\nFARR="+repr(p9c.FAR)+"\nTRKR="+repr(p9c.TRK)+"\n"+body)
