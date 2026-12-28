#include "../submit/LCR162.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);Solution s;t.eq(s.digitOneInNumber(0),0,"0");t.eq(s.digitOneInNumber(13),6,"13");t.eq(s.digitOneInNumber(100),21,"100");for(int n=0;n<1000;++n){int e=0;for(int x=1;x<=n;++x)for(char c:std::to_string(x))e+=(c=='1');t.eq(s.digitOneInNumber(n),e,show(n));}return t.finish();}
