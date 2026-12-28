#include "../submit/LCR163.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);Solution s;std::string all;for(int i=1;i<20000;++i)all+=std::to_string(i);for(int k=1;k<10000;++k)t.eq(s.findKthNumber(k),all[k-1]-'0',show(k));return t.finish();}
