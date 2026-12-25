import ctypes, os, shutil, subprocess, sys
W='/dev/shm/explorer-mudo'
shutil.rmtree(W, ignore_errors=True)
for d in ('casa/servidor','casa/fotos','casa/textos/dentro'): os.makedirs(f'{W}/{d}')
for i in range(30): open(f'{W}/casa/archivo {i}.txt','w').write('x'*i)
for i in range(8): open(f'{W}/casa/fotos/foto {i}.jpg','w').write('x')
fd=os.open('/dev/fuse',os.O_RDWR|os.O_CLOEXEC)
libc=ctypes.CDLL(None,use_errno=True)
opts=f'fd={fd},rootmode=40000,user_id={os.getuid()},group_id={os.getgid()},subtype=sshfs'.encode()
if libc.mount(b'nas:/datos',f'{W}/casa/servidor'.encode(),b'fuse',0,opts)!=0: sys.exit('mount: '+os.strerror(ctypes.get_errno()))
if '--enlace' in sys.argv: sys.argv.remove('--enlace'); os.symlink('servidor/docs',f'{W}/casa/enlace')
print(open('/proc/self/mountinfo').read().split('explorer-mudo')[1].splitlines()[0])
r=subprocess.run(sys.argv[1:])   # nobody ever reads from fd: the server is dead
os.close(fd)                     # now everything that waited gets an error
libc.umount2(f'{W}/casa/servidor'.encode(),2)
shutil.rmtree(W, ignore_errors=True)
sys.exit(r.returncode)
