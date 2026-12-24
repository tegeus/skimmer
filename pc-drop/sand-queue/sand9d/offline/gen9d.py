s=open('/mnt/project-files/cobra-vanguard/sand/queue/sand9/cv_sand9.py').read()
head=s[:s.index('SIMR=')].replace('SAND9','SAND9D').replace('diag_sand9','diag_sand9d')
body=s[s.index('import json'):].replace('sand9_backup.json','sand9d_backup.json').replace('SAND9','SAND9D')
T0='T=[(SM,"ScrapeSim2",SIMR),(NM,"ScrapeTint",NEARR),(NM,"ScrapeWPO",WPOR),(NM,"ScrapeNormal",NRMR),(FM,"TrackTint",FARR)]'
assert T0 in body;body=body.replace(T0,'T=[(SM,"ScrapeSim2",SIMR)]')
c0='        if b in c:n+=1;continue\n'
assert c0 in body;body=body.replace(c0,'        if b in c and a not in c:n+=1;continue\n')
SIMR=[('Fl),Fs*saturate((lob-0.15)*2.5)));','Fl),Fs));')]
open('/mnt/project-files/cobra-vanguard/sand/queue/sand9d/cv_sand9d.py','w').write(head+"SIMR="+repr(SIMR)+"\n"+body)
