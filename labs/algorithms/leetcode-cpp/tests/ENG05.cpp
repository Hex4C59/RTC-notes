#include "../submit/ENG05.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);TopK q(3);for(int x:{1,7,3,9,2})q.add(x);t.eq(q.values(),std::vector<int>({3,7,9}),"top");return t.finish();}
