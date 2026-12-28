#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <unistd.h>
/* sella CLOCK_MONOTONIC justo antes del exec y precarga la sonda solo en el programa medido */
int main(int c,char**v){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);char b[32];snprintf(b,sizeof b,"%lld",t.tv_sec*1000000000LL+t.tv_nsec);setenv("SONDA_T0",b,1);const char*p=getenv("SONDA_SO");if(p)setenv("LD_PRELOAD",p,1);execv(v[1],v+1);perror("execv");return 127;}
