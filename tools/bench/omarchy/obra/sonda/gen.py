#!/usr/bin/python3 -I
"""Genera sonda.c: envoltorios LD_PRELOAD que sellan cada llamada (nombre, hilo, inicio, duración)."""
import re,os,sys
H=os.path.dirname(os.path.abspath(__file__))+'/../home/.local/wgpu-native/include/webgpu/'
head=r'''#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/syscall.h>
#include <webgpu/webgpu.h>
#include <webgpu/wgpu.h>
#include <wayland-client.h>
#include <fontconfig/fontconfig.h>
#include <ft2build.h>
#include FT_FREETYPE_H
static int fd=-1; static long long t0;
static long long now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1000000000LL+t.tv_nsec;}
static void mark(const char*n,long long a){long long b=now();char s[160];int l=snprintf(s,sizeof s,"%s\t%ld\t%.3f\t%.3f\n",n,(long)syscall(SYS_gettid),(a-t0)/1e6,(b-a)/1e6);if(fd>=0&&write(fd,s,l)<0){}}
__attribute__((constructor))static void init(void){const char*p=getenv("SONDA_LOG");if(!p)return;fd=open(p,O_WRONLY|O_APPEND|O_CREAT|O_CLOEXEC,0600);const char*z=getenv("SONDA_T0");t0=z?atoll(z):now();mark("constructor",now());}
#define W(ret,name,params,args) ret name params { static ret(*real) params; if(!real) real=dlsym(RTLD_NEXT,#name); long long a=now(); ret rv_=real args; mark(#name,a); return rv_; }
#define V(name,params,args) void name params { static void(*real) params; if(!real) real=dlsym(RTLD_NEXT,#name); long long a=now(); real args; mark(#name,a); }
'''
want=sys.argv[1:]
src=open(H+'webgpu.h').read()+open(H+'wgpu.h').read()
out=[head]
for n in want:
    m=re.search(r'^(?:WGPU_EXPORT )?([A-Za-z0-9_ \*]+?)\s+'+n+r'\(([^;]*?)\)(?: WGPU_FUNCTION_ATTRIBUTE)?;',src,re.M)
    if not m: continue
    ret,params=m[1].replace('WGPU_EXPORT','').strip(),m[2].replace('WGPU_NULLABLE ','')
    args=','.join(re.findall(r'(\w+)\s*(?:,|$)',params))
    out.append(f'V({n},({params}),({args}))' if ret=='void' else f'W({ret},{n},({params}),({args}))')
out.append('''
W(struct wl_display*,wl_display_connect,(const char*n),(n))
W(int,wl_display_roundtrip,(struct wl_display*d),(d))
W(int,wl_display_read_events,(struct wl_display*d),(d))
W(int,wl_display_flush,(struct wl_display*d),(d))
W(FcBool,FcInit,(void),())
W(FcPattern*,FcFontMatch,(FcConfig*c,FcPattern*p,FcResult*r),(c,p,r))
W(FT_Error,FT_Init_FreeType,(FT_Library*l),(l))
W(FT_Error,FT_New_Face,(FT_Library l,const char*p,FT_Long i,FT_Face*f),(l,p,i,f))
W(FT_Error,FT_Render_Glyph,(FT_GlyphSlot s,FT_Render_Mode m),(s,m))''')
open(os.path.dirname(os.path.abspath(__file__))+'/sonda.c','w').write('\n'.join(out)+'\n')
