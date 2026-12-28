#include "../submit/ENG04.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);ManualTimerQueue q;int x=0;q.schedule(20,[&]{x+=2;});q.schedule(10,[&]{x+=1;});t.eq(q.runDue(15),1,"first");t.eq(x,1,"x1");t.eq(q.runDue(20),1,"second");t.eq(x,3,"x2");return t.finish();}
