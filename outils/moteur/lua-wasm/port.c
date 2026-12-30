#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <ctype.h>
#include <time.h>
#include "lua.h"
#include "lauxlib.h"
#include "lualib.h"
#define E(n) __attribute__((import_module("e"),import_name(#n)))
E(fmt) int js_fmt(char*buf,const char*fmt,double v);
E(num) double js_num(const char*,int);
E(file) int js_file(const char*,int);
E(copy) void js_copy(char*);
E(print) void js_print(const char*,int);
E(now) double js_now(void);
int errno;
void abort(void){__builtin_trap();}
int abs(int x){return x<0?-x:x;}
static unsigned long long seed=88172645463325252ull;
int rand(void){seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;return seed&0x7fffffff;}
void srand(unsigned s){seed=s*2654435761ull+88172645463325252ull;}
time_t time(time_t*t){return (time_t)(js_now()/1000);}
void*memcpy(void*d,const void*s,size_t n){__asm__("local.get %0\nlocal.get %1\nlocal.get %2\nmemory.copy 0, 0"::"r"(d),"r"(s),"r"(n));return d;}
void*memmove(void*d,const void*s,size_t n){__asm__("local.get %0\nlocal.get %1\nlocal.get %2\nmemory.copy 0, 0"::"r"(d),"r"(s),"r"(n));return d;}
void*memset(void*d,int c,size_t n){__asm__("local.get %0\nlocal.get %1\nlocal.get %2\nmemory.fill 0"::"r"(d),"r"(c),"r"(n));return d;}
int memcmp(const void*a,const void*b,size_t n){const unsigned char*x=a,*y=b;for(;n;n--,x++,y++)if(*x!=*y)return *x-*y;return 0;}
void*memchr(const void*a,int c,size_t n){const unsigned char*x=a;for(;n;n--,x++)if(*x==(unsigned char)c)return(void*)x;return 0;}
size_t strlen(const char*s){const char*p=s;while(*p)p++;return p-s;}
char*strchr(const char*s,int c){for(;;s++){if(*s==(char)c)return(char*)s;if(!*s)return 0;}}
char*strrchr(const char*s,int c){char*r=0;for(;;s++){if(*s==(char)c)r=(char*)s;if(!*s)return r;}}
int strcmp(const char*a,const char*b){while(*a&&*a==*b)a++,b++;return(unsigned char)*a-(unsigned char)*b;}
int strncmp(const char*a,const char*b,size_t n){for(;n;n--,a++,b++){if(*a!=*b)return(unsigned char)*a-(unsigned char)*b;if(!*a)return 0;}return 0;}
size_t strspn(const char*s,const char*k){size_t n=0;while(s[n]&&strchr(k,s[n]))n++;return n;}
size_t strcspn(const char*s,const char*k){size_t n=0;while(s[n]&&!strchr(k,s[n]))n++;return n;}
char*strpbrk(const char*s,const char*k){s+=strcspn(s,k);return*s?(char*)s:0;}
char*strstr(const char*s,const char*k){size_t n=strlen(k);for(;*s;s++)if(!strncmp(s,k,n))return(char*)s;return n?0:(char*)s;}
char*strcpy(char*d,const char*s){memcpy(d,s,strlen(s)+1);return d;}
char*strcat(char*d,const char*s){strcpy(d+strlen(d),s);return d;}
char*strncat(char*d,const char*s,size_t n){size_t l=strlen(d),k=strlen(s);if(k>n)k=n;memcpy(d+l,s,k);d[l+k]=0;return d;}
char*strerror(int e){return"error";}
typedef union{double d;unsigned long long u;}U;
double frexp(double x,int*e){U u={x};int k=(u.u>>52)&0x7ff;*e=0;if(!k){if(x==0)return x;x=frexp(x*0x1p64,e);*e-=64;return x;}if(k==0x7ff)return x;*e=k-1022;u.u=(u.u&0x800fffffffffffffull)|0x3fe0000000000000ull;return u.d;}
double ldexp(double x,int n){return x*pow(2,n);}
double modf(double x,double*i){*i=x<0?ceil(x):floor(x);return __builtin_isinf(x)?0:x-*i;}
static const double P10[]={1,1e1,1e2,1e3,1e4,1e5,1e6,1e7,1e8,1e9,1e10,1e11,1e12,1e13,1e14,1e15,1e16,1e17,1e18,1e19,1e20,1e21,1e22};
double strtod(const char*s,char**end){const char*p=s;while(isspace(*p))p++;int neg=0;if(*p=='-'||*p=='+')neg=*p++=='-';const char*b=p;unsigned long long m=0;int nd=0,fr=0,any=0;
  while(isdigit(*p)){m=m*10+(*p++-'0');if(m)nd++;any=1;}if(*p=='.'){p++;while(isdigit(*p)){m=m*10+(*p++-'0');if(m)nd++;fr++;any=1;}}
  if(!any){*end=(char*)s;return 0;}int ex=0;const char*q=p;if(*q=='e'||*q=='E'){q++;if(*q=='+'||*q=='-')q++;if(isdigit(*q)){while(isdigit(*q))q++;p=q;ex=1;}}
  *end=(char*)p;double v=(!ex&&nd<=15&&fr<=22)?(double)m/P10[fr]:js_num(b,p-b);return neg?-v:v;}
int sprintf(char*o,const char*f,...){va_list a;va_start(a,f);char*b=o;
  while(*f){if(*f!='%'){*o++=*f++;continue;}if(f[1]=='%'){*o++='%';f+=2;continue;}
    char sp[32];int n=0,ll=0;sp[n++]=*f++;while(*f&&!isalpha(*f)&&n<24)sp[n++]=*f++;while(*f=='l'){ll++;f++;}char c=*f++;sp[n++]=c;sp[n]=0;double v;
    if(c=='s'){const char*s=va_arg(a,const char*);int L=strlen(s),pr=-1,w=0,left=0;const char*q=sp+1;while(*q=='-'||*q=='0'||*q==' '||*q=='+'||*q=='#')if(*q++=='-')left=1;while(isdigit(*q))w=w*10+*q++-'0';if(*q=='.'){q++;pr=0;while(isdigit(*q))pr=pr*10+*q++-'0';}if(pr>=0&&L>pr)L=pr;if(!left)while(w-->L)*o++=' ';memcpy(o,s,L);o+=L;if(left)while(w-->L)*o++=' ';continue;}
    if(c=='p'){v=(double)(unsigned)va_arg(a,void*);sp[n-1]='x';}
    else if(c=='d'||c=='i')v=ll>=2?(double)va_arg(a,long long):(double)va_arg(a,int);
    else if(c=='u'||c=='x'||c=='X'||c=='o')v=ll>=2?(double)va_arg(a,unsigned long long):(double)va_arg(a,unsigned);
    else if(c=='c'){*o++=(char)va_arg(a,int);continue;}
    else v=va_arg(a,double);
    if((c=='d'||(c=='g'&&!strcmp(sp,"%.14g")))&&n<=(c=='d'?2:5)&&v==floor(v)&&fabs(v)<1e14){char t[20];int k=0;unsigned long long u=fabs(v);if(v<0||(v==0&&__builtin_signbit(v)&&c=='g'))*o++='-';do t[k++]='0'+u%10;while(u/=10);while(k)*o++=t[--k];continue;}
    o+=js_fmt(o,sp,v);}
  *o=0;va_end(a);return o-b;}
/* allocateur par classes de taille */
extern unsigned char __heap_base;static unsigned top,lim;static void*fl[256];
static inline int cls(unsigned n,unsigned*sz){if(n<=1024){int c=(n+15)>>4;*sz=c<<4;return c;}int b=31-__builtin_clz(n-1);unsigned st=1u<<(b-2);unsigned r=(n+st-1)&~(st-1);*sz=r;return 65+(b-10)*4+((r-(1u<<b))/st-1);}
static void*al(unsigned n){unsigned s;int c=cls(n,&s);void*p=fl[c];if(p){fl[c]=*(void**)p;return p;}if(!top){top=((unsigned)&__heap_base+15)&~15u;lim=__builtin_wasm_memory_size(0)<<16;}
  if(top+s>lim){unsigned need=(top+s-lim+0xffff)>>16;if(need<256)need=256;if(__builtin_wasm_memory_grow(0,need)==(size_t)-1)return 0;lim=__builtin_wasm_memory_size(0)<<16;}p=(void*)top;top+=s;return p;}
static void fr(void*p,unsigned n){unsigned s;int c=cls(n,&s);*(void**)p=fl[c];fl[c]=p;}
static void*L_alloc(void*ud,void*p,size_t o,size_t n){if(!p)return n?al(n):0;if(!n){if(o)fr(p,o);return 0;}unsigned a,b;if(cls(o,&a)==cls(n,&b))return p;void*q=al(n);if(!q)return 0;memcpy(q,p,o<n?o:n);fr(p,o);return q;}
static int f_read(lua_State*L){size_t n;const char*s=luaL_checklstring(L,1,&n);int k=js_file(s,n);if(k<0)return 0;luaL_Buffer b;char*p=luaL_buffinitsize(L,&b,k);js_copy(p);luaL_pushresultsize(&b,k);return 1;}
static int f_print(lua_State*L){size_t n;const char*s=luaL_checklstring(L,1,&n);js_print(s,n);return 0;}
static int f_now(lua_State*L){lua_pushnumber(L,js_now());return 1;}
static int f_tb(lua_State*L){const char*m=lua_tostring(L,1);luaL_traceback(L,L,m?m:"?",1);return 1;}
static int f_panic(lua_State*L){const char*s=lua_tostring(L,-1);if(s)js_print(s,strlen(s));return 0;}
static lua_State*S;
#define X(n) __attribute__((export_name(#n)))
X(init)void init(void){S=lua_newstate(L_alloc,0);lua_atpanic(S,f_panic);
  static const luaL_Reg libs[]={{"_G",luaopen_base},{"coroutine",luaopen_coroutine},{"table",luaopen_table},{"string",luaopen_string},{"bit32",luaopen_bit32},{"math",luaopen_math},{"debug",luaopen_debug},{0,0}};
  for(const luaL_Reg*l=libs;l->func;l++){luaL_requiref(S,l->name,l->func,1);lua_pop(S,1);}
  lua_register(S,"__read",f_read);lua_register(S,"__print",f_print);lua_register(S,"__now",f_now);lua_gc(S,LUA_GCSETPAUSE,160);}
X(alloc)char*alloc(int n){return al(n);}
X(release)void release(char*p,int n){fr(p,n);}
static size_t rl;
X(run)const char*run(const char*s,int n){lua_settop(S,0);lua_pushcfunction(S,f_tb);int r=luaL_loadbuffer(S,s,n,"=js");if(!r)r=lua_pcall(S,0,1,1);const char*o=lua_tolstring(S,-1,&rl);if(!o){o="";rl=0;}if(r)rl|=0x40000000;return o;}
X(rlen)int rlen(void){return rl;}
