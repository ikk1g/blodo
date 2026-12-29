#!/usr/bin/python3
"""Banco para Hyprland: cada programa en bwrap + D-Bus propio, medido por capturas de una salida virtual."""
import os,sys,json,time,subprocess,shutil,signal,re,csv
W=os.path.expanduser('~/.cache/explorer-medidas'); OUT='MEDIR'; OX=4000; WS=0; HZ=os.sysconf('SC_CLK_TCK')
A=W+'/apps'; D=W+'/data'; UID=os.getuid(); HOMEDIR=os.path.expanduser('~')
APPS={'blodo':[A+'/blodo/squashfs-root/AppRun'],
 'flea':['/usr/bin/flea','--gui'],
 'folio':['/usr/bin/folio'],
 'strata':[A+'/strata/strata-1.5.1-x86_64-unknown-linux-gnu/strata'],
 'maia':[A+'/maia/maia-0.8.1-linux-x86_64/bin/maia'],
 'openx':[A+'/openx/usr/bin/openxplorer'],
 'appimage':[W+'/dl/blodo/Blodo-x86_64.AppImage']}
DIRS={'100k':D+'/d100k','media':D+'/media','search':D+'/tree','normal':D+'/normal','rejilla':D+'/media'}
NAMES={'100k':(r'fichero',3),'media':(r'foto_|clip_',3),'search':(r'zanahoria.{0,2}\d',1),'normal':(r'informe|Descargas|Documentos|Proyectos',3),'rejilla':(r'foto_|clip_',3)}

def hy(*a): return subprocess.run(['hyprctl',*a],capture_output=True,text=True).stdout
SEEDDIR=None
EXTRA={}
def clients(): return [c for c in json.loads(hy('clients','-j')) if c['workspace']['id']==WS]
def grab():
    b=subprocess.run(['grim','-o',OUT,'-t','ppm','-'],capture_output=True,check=True).stdout
    return b[b.index(b'255\n')+4:]
def crop(f,r):
    x,y,w,h=r; return b''.join(f[(j*1920+x)*3:(j*1920+x+w)*3] for j in range(y,y+h))
def tree(root):
    par={}
    for p in os.listdir('/proc'):
        if p.isdigit():
            try: s=open(f'/proc/{p}/stat').read()
            except OSError: continue
            f=s[s.rindex(')')+2:].split(); par[int(p)]=(int(f[1]),s[s.index('(')+1:s.rindex(')')],sum(map(int,f[11:15])))
    got={root}; n=0
    while n!=len(got):
        n=len(got); got|={p for p,v in par.items() if v[0] in got}
    return {p:par[p] for p in got if p in par}
SKIP={'bwrap','dbus-run-sessio','dbus-daemon'}
def cpu(t): return sum(v[2] for v in t.values() if v[1] not in SKIP)/HZ
def pss(t):
    tot=0
    for p,v in t.items():
        if v[1] in SKIP: continue
        try: tot+=int(re.search(r'^Pss:\s+(\d+)',open(f'/proc/{p}/smaps_rollup').read(),re.M)[1])
        except Exception: pass
    return tot/1024
def launch(app,path,jail=True):
    h=W+'/run/h'; shutil.rmtree(h,ignore_errors=True)
    if SEEDDIR and os.path.isdir(SEEDDIR): shutil.copytree(SEEDDIR,h)
    env={'HOME':h,'PATH':os.environ.get('PREPATH','')+'/usr/bin','LANG':'en_US.UTF-8','XDG_CONFIG_HOME':h+'/.config','XDG_CACHE_HOME':h+'/.cache',
         'XDG_DATA_HOME':h+'/.local/share','XDG_STATE_HOME':h+'/.local/state','XDG_RUNTIME_DIR':f'/run/user/{UID}',
         'XDG_SESSION_TYPE':'wayland','XDG_CURRENT_DESKTOP':'Hyprland','WAYLAND_DISPLAY':os.environ['WAYLAND_DISPLAY'],'USER':'demo'}
    for k in env:
        if k.startswith('XDG_') and env[k].startswith(h): os.makedirs(env[k],exist_ok=True)
    cmd=['dbus-run-session','--config-file='+os.path.join(os.path.dirname(os.path.abspath(__file__)),'bus.conf'),'--',*APPS[app],path]
    if jail:
        sock=f'/run/user/{UID}/'+env['WAYLAND_DISPLAY']
        cmd=['bwrap','--dev-bind','/','/','--tmpfs',HOMEDIR,'--bind',W,W,'--tmpfs','/tmp','--perms','0700','--tmpfs',f'/run/user/{UID}',
             '--bind',sock,sock,'--unshare-pid','--die-with-parent','--']+cmd
    else:
        r=W+'/run/rt'; shutil.rmtree(r,ignore_errors=True); os.makedirs(r,mode=0o700)
        env['WAYLAND_DISPLAY']=f'/run/user/{UID}/'+env['WAYLAND_DISPLAY']; env['XDG_RUNTIME_DIR']=r
    env.update(EXTRA)
    log=open(W+f'/run/{app}.log','wb')
    return subprocess.Popen(cmd,env=env,cwd=D,stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True)
def stop(p):
    try: os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError: pass
    p.wait()
    for _ in range(100):
        if not clients(): return
        time.sleep(.05)
    raise SystemExit('queda una ventana en el espacio de pruebas')

class Watch:
    def __init__(s,p,t0): s.p=p; s.t0=t0; s.frames=[]; s.rect=None; s.addr=None; s.cls=None
    def until_quiet(s,quiet=2.0,limit=60):
        start=time.time(); last=start; hist=[]; cpus=[]
        while True:
            t=time.time(); f=grab()
            if s.rect is None:
                c=clients()
                if c:
                    c=c[0]; s.addr=c['address']; s.cls=c['class']
                    # Geometria logica -> fisica
                    x=int((c['at'][0]-OX)*1.6); y=int(c['at'][1]*1.6); w=int(c['size'][0]*1.6); h=int(c['size'][1]*1.6)
                    s.rect=(max(x,0),max(y,0),min(w,1920-x),min(h,1200-y))
            if s.rect:
                k=crop(f,s.rect)
                if k not in hist:
                    s.frames.append((t,k)); last=t
                if not hist or hist[-1]!=k: hist=(hist+[k])[-2:]
            tr=tree(s.p.pid); cpus.append((t,cpu(tr)))
            if s.rect and t-last>=quiet:
                old=[c for tt,c in cpus if tt<=t-quiet]
                if old and cpus[-1][1]-old[-1]<=0.1*quiet: return last,tr,False
            if t-start>limit: return last,tr,True

def ocr(k,rect):
    w,h=rect[2],rect[3]
    img=subprocess.run(['magick','-size',f'{w}x{h}','-depth','8','rgb:-','-colorspace','gray','-resize','150%','png:-'],input=k,capture_output=True,check=True).stdout
    return subprocess.run(['tesseract','stdin','stdout','--psm','11'],input=img,capture_output=True,env={**os.environ,'OMP_THREAD_LIMIT':'4'}).stdout.decode(errors='ignore')
def first(frames,rect,pat,n):
    ok=lambda i: len(re.findall(pat,ocr(frames[i][1],rect),re.I))>=n
    if not frames or not ok(len(frames)-1): return None
    lo,hi=0,len(frames)-1
    while lo<hi:
        m=(lo+hi)//2
        if ok(m): hi=m
        else: lo=m+1
    return frames[lo][0]
def save(k,rect,path):
    subprocess.run(['magick','-size',f'{rect[2]}x{rect[3]}','-depth','8','rgb:-',path],input=k,check=True)
def send(addr,mods,key):
    hy('eval',f'hl.dispatch(hl.dsp.send_shortcut({{mods="{mods}", key="{key}", window="address:{addr}"}}))')

def run(app,test,rnd,jail=True,keys=None):
    while clients(): raise SystemExit('espacio de pruebas ocupado')
    base=grab(); t0=time.time(); p=launch(app,DIRS[test],jail)
    r={'programa':app,'prueba':test,'ronda':rnd}
    try:
        w=Watch(p,t0); last,tr,to=w.until_quiet(limit=90 if test!='normal' else 30)
        if not w.rect: r['nota']='sin ventana'; return r
        b=crop(base,w.rect)
        vis=next((t for t,k in w.frames if k!=b),None)
        r.update(clase=w.cls,ventana_ms=vis and round((vis-t0)*1000),terminado_ms=round((last-t0)*1000),cpu_s=round(cpu(tr),2),pss_mb=round(pss(tr),1),nota='sin reposo' if to else '')
        os.makedirs(W+'/shots',exist_ok=True); save(w.frames[-1][1],w.rect,f'{W}/shots/{app}-{test}-{rnd}.png')
        pat,n=NAMES[test]
        if test!='search':
            nt=first(w.frames,w.rect,pat,n); r['nombres_ms']=nt and round((nt-t0)*1000)
        else:
            w.frames=[]; c0=cpu(tree(p.pid)); t1=time.time()
            for mods,key in ([('CTRL','e'),('CTRL','f')] if app=='maia' else [('CTRL','f')]): send(w.addr,mods,key)
            time.sleep(.15)
            for ch in 'zanahoria': send(w.addr,'',ch)
            if app=='openx': send(w.addr,'','Return')
            last,tr,to=w.until_quiet(quiet=2.5,limit=60)
            nt=first(w.frames,w.rect,pat,n)
            r.update(primero_ms=nt and round((nt-t1)*1000),completo_ms=nt and round((last-t1)*1000),cpu_s=round(cpu(tr)-c0,2),pss_mb=round(pss(tr),1),nota='sin reposo' if to else '')
            if w.frames: save(w.frames[-1][1],w.rect,f'{W}/shots/{app}-{test}-{rnd}.png')
    finally: stop(p)
    return r

FIELDS='programa prueba ronda ventana_ms nombres_ms terminado_ms primero_ms completo_ms cpu_s pss_mb clase nota'.split()
def log(r,name):
    f=f'{W}/omarchy/{name}.csv'; new=not os.path.exists(f)
    with open(f,'a',newline='') as o:
        c=csv.DictWriter(o,FIELDS,lineterminator='\n')
        if new: c.writeheader()
        c.writerow(r)
    print(' '.join(f'{k}={v}' for k,v in r.items() if k!='prueba'),flush=True)
if __name__=='__main__':
    test,apps,rounds,name=sys.argv[1],sys.argv[2].split(','),sys.argv[3],sys.argv[4]
    a,b=map(int,rounds.split('-'))
    for n in range(a,b+1):
        k=(n-1)%len(apps)
        for app in apps[k:]+apps[:k]: log(run(app,test,n),name)
