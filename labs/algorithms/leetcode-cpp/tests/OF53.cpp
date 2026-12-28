#include "../submit/OF53.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);Solution s;std::vector<int>a{2,3,1,0,2,5,3};t.eq(s.findDuplicate(a),2,"sample");std::vector<int>b{1,1};t.eq(s.findDuplicate(b),1,"small");return t.finish();}
