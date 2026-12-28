#include "../submit/LCR187.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);Solution s;t.eq(s.iceBreakingGame(5,3),3,"example");for(int n=1;n<100;++n)for(int k=1;k<20;++k){int pos=0;for(int size=2;size<=n;++size)pos=(pos+k)%size;t.eq(s.iceBreakingGame(n,k),pos,show(n)+","+show(k));}return t.finish();}
