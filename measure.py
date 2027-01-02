import os,subprocess,re,statistics,csv
from pathlib import Path
with open('runs.csv','w') as f:
 out=csv.writer(f);out.writerow(['fixture','build','round','grid_ms','peak_rss_MiB','cache_entries'])
 for case in ['Empty','Photos']:
  data={'before':[],'after':[]}
  for i in range(21):
   for v in (['before','after'] if i%2 else ['after','before']):
    p=subprocess.Popen([f'./{v}/bench','-',str(Path(case).resolve())],stderr=subprocess.PIPE)
    _,status,r=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(status)
    log=p.stderr.read().decode()
    m=re.search(r'grid (\d+) due 0 made (\d+)',log)
    assert not status and m,log
    if i:
     row=[int(m[1])/1e6,r.ru_maxrss/1024,int(m[2])]
     data[v].append(row);out.writerow([case,v,i,*row])
  for v,rows in data.items():print(case,v,[statistics.median(c) for c in zip(*rows)],flush=True)
