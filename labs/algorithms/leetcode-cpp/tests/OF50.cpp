#include "../submit/OF50.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);Solution s;t.eq(s.firstUnique("abaccdeff"),'b',"sample");t.eq(s.firstUnique("aabb"),'#',"none");return t.finish();}
