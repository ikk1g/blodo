#!/usr/bin/python3
"""AppImage contra extraido (10 veces alternando) y prueba de uso: teclado, raton, miniaturas, busqueda."""
import os,sys,time,socket,threading,subprocess,statistics as st,json,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bench as B
B.APPS['extraido']=B.APPS['blodo']
S=f"{os.environ['XDG_RUNTIME_DIR']}/hypr/{os.environ['HYPRLAND_INSTANCE_SIGNATURE']}/.socket2.sock"
def close(p,addr):
    B.hy('eval',f'hl.dispatch(hl.dsp.window.close({{window="address:{addr}"}}))')
    try: p.wait(5); clean=True
    except subprocess.TimeoutExpired: clean=False
    B.stop(p); return clean
def one(app):
    s=socket.socket(socket.AF_UNIX); s.connect(S); s.settimeout(15)
    t0=time.time(); p=B.launch(app,B.DIRS['normal'],jail=False); buf=b''
    while True:
        buf+=s.recv(4096)
        l=[x for x in buf.split(b'\n')[:-1] if x.startswith(b'openwindow>>') and b'blodo' in x.lower()]
        if l: break
    ms=(time.time()-t0)*1000; addr='0x'+l[0].split(b'>>')[1].split(b',')[0].decode(); s.close()
    time.sleep(.8); tr=B.tree(p.pid); mem=B.pss(tr); clean=close(p,addr)
    return ms,mem,clean
def timing():
    rows=['programa,ronda,ventana_ms,pss_mb,cierre_limpio']; res={'appimage':[],'extraido':[]}
    for app in res: one(app)
    for n in range(1,11):
        for app in (['appimage','extraido'] if n%2 else ['extraido','appimage']):
            ms,mem,clean=one(app); res[app].append((ms,mem)); rows.append(f'{app},{n},{ms:.0f},{mem:.1f},{int(clean)}')
    open(B.W+'/omarchy/appimage.csv','w').write('\n'.join(rows)+'\n')
    for a,v in res.items():
        for i,name in ((0,'ventana_ms'),(1,'pss_mb')):
            x=[r[i] for r in v]; print(a,name,f'{st.median(x):.0f} [{min(x):.0f}-{max(x):.0f}]')
def shot(n): B.save(B.crop(B.grab(),(0,0,1920,1200)),(0,0,1920,1200),f'{B.W}/run/u-{n}.png')
def click(x,y,addr,button=272):
    # el puntero se presta menos de un segundo y se devuelve donde estaba
    old=json.loads(B.hy('cursorpos','-j')); act=json.loads(B.hy('activewindow','-j') or '{}').get('address')
    B.hy('eval',f'hl.dispatch(hl.dsp.cursor.move({{x={4000+x/1.6:.0f}, y={y/1.6:.0f}}}))'); time.sleep(.15)
    B.send(addr,'',f'mouse:{button}'); time.sleep(.15)
    B.hy('eval',f'hl.dispatch(hl.dsp.cursor.move({{x={old["x"]}, y={old["y"]}}}))')
    if act: B.hy('eval',f'hl.dispatch(hl.dsp.focus({{window="address:{act}"}}))')
    time.sleep(1)
def use():
    p=B.launch('appimage',B.DIRS['media'],jail=False)
    try:
        time.sleep(1.5); c=B.clients()[0]; a=c['address']; shot('1-abierto')
        for k in ['Down']*5: B.send(a,'',k)
        time.sleep(.5); shot('2-flechas')
        B.send(a,'','space'); time.sleep(1.5); shot('3-vista-rapida')
        B.send(a,'','Escape'); time.sleep(.5)
        for ch in 'foto_01': B.send(a,'','underscore' if ch=='_' else ch)
        time.sleep(.8); shot('4-filtro'); B.send(a,'','Escape'); time.sleep(.5)
        return p,a
    except Exception:
        B.stop(p); raise
if __name__=='__main__':
    if sys.argv[1]=='tiempo': timing()
    else:
        p,a=use(); json.dump({'pid':p.pid,'addr':a},open(B.W+'/run/u.json','w'))
        for step in sys.argv[2:]: pass
        r=B.W+'/run'
        print('esperando ordenes')
        cmd=r+'/u.cmd'
        if os.path.exists(cmd): os.remove(cmd)
        end=time.time()+240
        try:
            while time.time()<end:
                if os.path.exists(cmd):
                    time.sleep(.2); d=open(cmd).read(); os.remove(cmd)
                    if d.startswith('fin'): break
                    exec(d,{**globals(),'a':a}); open(r+'/u.ok','w').write('ok')
                time.sleep(.2)
        finally:
            print('cierre limpio',close(p,a))
