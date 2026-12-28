#include "gcrt/runtime.hpp"
#include <cstdio>
#include <cstdlib>
using namespace gcrt;
extern "C" void hle_ColosseumThreadExecute(gc_ctx*);
extern "C" void hle_ColosseumThreadYield(gc_ctx*);
constexpr unsigned Current=0x8047AC00, Fpu=0x8047AC10, Run=0x8047AC20, Scheduler=0x8047AC24;
constexpr unsigned T0=0x80500000,T1=0x80500040,C0=0x80501000,C1=0x80501200,S=0x80501400;
constexpr unsigned E0=0x80004000,E1=0x80004004,Exit=0x80004008;
unsigned checks=0, entries[2]={}, exits=0;
void ck(bool v,const char* m){if(!v){std::fprintf(stderr,"FAIL %s\n",m);std::abort();}++checks;}
void entry(gc_ctx* c,unsigned n){
 ++entries[n];
 int local=12500+n;
 ck(c->r[1]==0x81000000u+0x10000u*n,"initial guest stack");
 c->r[31]=0x12340000u+n;
 c->f[2]=31.0+n;c->ps1[2]=62.0+n;
 c->lr=0x80006000u+n*4;
 hle_ColosseumThreadYield(c);
 ck(local==12500+int(n),"native call frame survived");
 ck(c->r[31]==0x12340000u+n,"saved GPR survived");
 ck(c->r[1]==0x81100000u+0x10000u*n,"relocated stack restored");
 ck(c->f[2]==31.0+n,"saved FPR restored");
 ck(c->ps1[2]==(n?200.0:100.0),"unsaved PS1 preserved from dispatcher");
}
void a(gc_ctx* c){entry(c,0);}
void b(gc_ctx* c){entry(c,1);}
void finish(gc_ctx* c){
 ++exits;write8(read32(Current)+0x15,1);c->lr=0x80007000;
 hle_ColosseumThreadYield(c);
 std::abort();
}
void dispatch(gc_ctx* c,unsigned t,unsigned ctx){
 write32(Current,t);write32(Run,ctx);write32(Scheduler,S);write32(Fpu,1);
 c->lr=0x80005000;
 hle_ColosseumThreadExecute(c);
 ck(current_context()==c,"returned to scheduler fiber");
}
void initialize(unsigned t,unsigned ctx,unsigned ep,unsigned n){
 write8(t+8,1);write8(t+0x15,0);
 write32(ctx+4,0x81000000u+0x10000u*n);
 write32(ctx+0x80,ep);write32(ctx+0x84,Exit);
}
int main(){
 if(!memory_init())return 2;
 gc_func_entry f[]={{E0,E0+4,a},{E1,E1+4,b},{Exit,Exit+4,finish}};
 cpu_init({f,3,0});
 auto c=current_context();c->mem=gc_mem;c->r[1]=0x81700000;c->r[3]=43;
 initialize(T0,C0,E0,0);initialize(T1,C1,E1,1);
 dispatch(c,T0,C0);ck(entries[0]==1&&fiber_count()==2,"first suspended fiber");
 ck(read32(C0+0x80)==0x80006000&&read32(C0+0x7c)==0x12340000,"first saved context");
 dispatch(c,T1,C1);ck(entries[1]==1&&fiber_count()==3,"second suspended fiber");
 ck(read32(C1+0x80)==0x80006004,"second saved continuation");
 write32(C0+4,0x81100000);c->ps1[2]=100;
 dispatch(c,T0,C0);ck(exits==1&&fiber_count()==2,"first exit released");
 write32(C1+4,0x81110000);c->ps1[2]=200;
 dispatch(c,T1,C1);ck(exits==2&&fiber_count()==1,"second exit released");
 initialize(T0,C0,E0,0);dispatch(c,T0,C0);ck(entries[0]==2,"slot reused as fresh fiber");
 write32(C0+4,0x81100000);c->ps1[2]=100;
 dispatch(c,T0,C0);ck(exits==3&&fiber_count()==1,"reused slot released");
 std::printf("Colosseum coroutine fixture: %u checks passed\n",checks);
}
