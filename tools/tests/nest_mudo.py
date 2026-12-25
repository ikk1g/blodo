"""A dead server in the user's folder: nothing else may stop. Run through mudo.sh"""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from nest import *
S=os.environ.get("PRUEBAS", "/tmp/explorer-pruebas"); OUT=os.environ['NEST']; C='/dev/shm/explorer-mudo/casa'
X0,Y0=50,64; SIDE,BAR,HEAD,ROW=212,56,32,30
row=lambda n:(X0+SIDE+120,Y0+BAR+HEAD+n*ROW+15)
k=kwin()
try:
    a=app(f'{S}/bin/explorer',args=(C,),home=C,log='mudo.log')
    p=Pretend(); time.sleep(1.2)
    def snap(n): shot(f'{OUT}/mudo-{n}.png'); print(n,'vivo' if a.poll() is None else 'MUERTO',open(OUT+'/mudo.log').read().strip().splitlines()[-1:] )
    snap('1-casa')
    for i in range(int(sys.argv[1]) if len(sys.argv)>1 else 4):
        # go to the dead folder by hand and come back
        p.key(38,(CTRL,)); time.sleep(0.1); p.write('~/servidor'); p.key(ENTER); time.sleep(0.4)
        if i==0: snap('2-servidor')
        p.key(38,(CTRL,)); time.sleep(0.1); p.write('~/fotos'); p.key(ENTER); time.sleep(0.4)
        if i==0: snap('3-fotos')
    snap('4-fotos-otra-vez')
    p.key(33,(CTRL,)); time.sleep(0.1)
    p.key(ESC)
    p.key(38,(CTRL,)); time.sleep(0.1); p.write('~/textos'); p.key(ENTER); time.sleep(0.4); snap('5-textos')
    t=time.time(); p.key(16,(CTRL,))
    try: a.wait(4); print(f'cerrado en {(time.time()-t)*1000:.0f} ms')
    except subprocess.TimeoutExpired: print('NO SE CIERRA'); a.kill()
finally:
    k.terminate(); k.wait(5)
print(open(OUT+'/mudo.log').read()[-600:])
