import sys;sys.path.insert(0,'/tmp/hl');import p9d
s=open('/mnt/project-files/cobra-vanguard/sand/queue/sand9/cv_sand9.py').read()
head=s[:s.index('SIMR=')].replace('SAND9','SAND9C').replace('diag_sand9','diag_sand9c')
body=s[s.index('import json'):].replace('sand9_backup.json','sand9c_backup.json').replace('SAND9','SAND9C')
assert 'T=[(SM,"ScrapeSim2",SIMR),(NM,"ScrapeTint",NEARR),(NM,"ScrapeWPO",WPOR),(NM,"ScrapeNormal",NRMR),(FM,"TrackTint",FARR)]' in body
open('/mnt/project-files/cobra-vanguard/sand/queue/sand9c/cv_sand9c.py','w').write(head+"SIMR="+repr(p9d.R)+"\nNEARR="+repr(p9d.NEAR)+"\nWPOR="+repr(p9d.WPO)+"\nNRMR="+repr(p9d.NRM)+"\nFARR="+repr(p9d.FAR)+"\n"+body)
