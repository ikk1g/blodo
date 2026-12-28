#!/usr/bin/python3
"""Momento en que se ven los nombres, capturando solo tres filas de la columna de nombres (salida a 240 Hz)."""
import os,sys,time,subprocess,re,statistics as st,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bench as B
PAT={'normal':r'informe|Document|Fotos|Musica|Proyect','100k':r'fichero'}
def part(g):
    b=subprocess.run(['grim','-g',g,'-t','ppm','-'],capture_output=True,check=True).stdout
    return b[b.index(b'255\n')+4:]
def reference(app,test):
    p=B.launch(app,B.DIRS[test])
    try:
        time.sleep(2); c=B.clients()[0]
        x,y=c['at']; w,h=c['size']
        full=B.crop(B.grab(),(int((x-4000)*1.6),int(y*1.6),int(w*1.6),int(h*1.6)))
        B.save(full,(0,0,int(w*1.6),int(h*1.6)),B.W+'/run/ref.png')
        tsv=subprocess.run(['tesseract',B.W+'/run/ref.png','stdout','--psm','11','tsv'],capture_output=True,text=True).stdout
        hit=[l.split('\t') for l in tsv.splitlines()[1:]]
        hit=[(int(f[6]),int(f[7]),int(f[8]),int(f[9])) for f in hit if len(f)==12 and re.search(PAT[test],f[11],re.I)]
        hit=[r for r in hit if r[0]>150 and r[1]>110]
        hit.sort(key=lambda r:r[1]); rows=hit[1:4]
        x0=min(r[0] for r in rows); y0=min(r[1] for r in rows); x1=max(r[0]+r[2] for r in rows); y1=max(r[1]+r[3] for r in rows)
        g=f'{int(x+x0/1.6)},{int(y+y0/1.6)} {int((x1-x0)/1.6)}x{int((y1-y0)/1.6)}'
        ref=part(g)
    finally: B.stop(p)
    px=[ref[i:i+3] for i in range(0,len(ref),3)]
    bg=max(set(px),key=px.count)
    ink=[i for i in range(0,len(ref),3) if abs(ref[i+1]-bg[1])>50]
    return g,ref,ink
def once(app,test,g,ref,ink):
    t0=time.time(); p=B.launch(app,B.DIRS[test]); prev=t0; gaps=[]
    try:
        while time.time()-t0<8:
            a=time.time(); f=part(g); e=time.time(); gaps.append(e-a)
            if sum(abs(f[i+1]-ref[i+1])<30 for i in ink)>=.8*len(ink): return ((a+e)/2-t0)*1000,st.median(gaps)*1000
        return None,st.median(gaps)*1000
    finally: B.stop(p)
rows=['programa,prueba,ronda,nombres_ms,paso_captura_ms']
apps=['blodo','flea','maia']
for test in ['normal','100k']:
    refs={a:reference(a,test) for a in apps}
    for a in apps: print(a,test,refs[a][0],len(refs[a][2]),flush=True)
    res={a:[] for a in apps}; gap=[]
    for n in range(1,11):
        k=n%3
        for a in apps[k:]+apps[:k]:
            ms,gp=once(a,test,*refs[a]); gap.append(gp)
            rows.append(f'{a},{test},{n},{ms:.0f},{gp:.1f}' if ms else f'{a},{test},{n},,{gp:.1f}')
            if ms: res[a].append(ms)
    for a,v in res.items(): print(test,a,f'{st.median(v):.0f} [{min(v):.0f}-{max(v):.0f}] n={len(v)}')
    print('paso de captura',f'{st.median(gap):.1f}')
open(B.W+'/omarchy/fino.csv','w').write('\n'.join(rows)+'\n')
