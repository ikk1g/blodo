#!/usr/bin/python3
"""Variantes del AppImage (mismo runtime y contenido): tiempo hasta openwindow, 10 veces alternando."""
import os,sys,statistics as st,subprocess,time,signal,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bench as B, appimage as A
W=B.W
V={'actual_zstd128k':W+'/dl/blodo/Blodo-x86_64.AppImage','sin_comprimir':W+'/repack/sincomp.AppImage',
   'zstd_1m':W+'/repack/zstd1m.AppImage','128k_grandes_sin_comprimir':W+'/repack/mixto128k.AppImage'}
for k,v in V.items(): B.APPS[k]=[v]
B.APPS['extraido']=B.APPS['blodo']
names=list(V)+['extraido']
for n in names: A.one(n)
res={n:[] for n in names}; rows=['variante,ronda,ventana_ms,pss_mb,bytes']
for r in range(1,11):
    k=r%len(names)
    for n in names[k:]+names[:k]:
        ms,mem,_=A.one(n); res[n].append((ms,mem))
        rows.append(f"{n},{r},{ms:.0f},{mem:.1f},{os.path.getsize(V[n]) if n in V else ''}")
open(W+'/omarchy/reempaque.csv','w').write('\n'.join(rows)+'\n')
for n in names:
    x=[a for a,_ in res[n]]; print(n,f'{st.median(x):.0f} [{min(x):.0f}-{max(x):.0f}]',f'pss {st.median([m for _,m in res[n]]):.0f}')
# montaje solo: hasta que el runtime escribe el punto de montaje
for n,v in V.items():
    mount=[]; read=[]
    for i in range(10):
        t=time.time(); p=subprocess.Popen([v,'--appimage-mount'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,start_new_session=True)
        d=p.stdout.readline().decode().strip(); mount.append((time.time()-t)*1000)
        t=time.time()
        for f in ('usr/bin/blodo','usr/lib/libwgpu_native.so'): open(d+'/'+f,'rb').read()
        read.append((time.time()-t)*1000)
        p.send_signal(signal.SIGINT)
        try: p.wait(3)
        except subprocess.TimeoutExpired: os.killpg(p.pid,signal.SIGTERM); p.wait()
    print('montaje',n,f'{st.median(mount):.1f} ms; leer binario+wgpu enteros {st.median(read):.1f} ms')
