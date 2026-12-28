#include "../submit/LCR186.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);Solution s;std::vector<int>a{0,0,1,2,5};t.require(s.checkDynasty(a),"valid");std::vector<int>b{0,0,2,2,5};t.require(!s.checkDynasty(b),"duplicate");std::vector<int>c{0,0,1,2,6};t.require(!s.checkDynasty(c),"gap");return t.finish();}
