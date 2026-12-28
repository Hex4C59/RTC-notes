#include "../submit/LCR137.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);Solution s;t.require(s.articleMatch("aa","a*"),"a*");t.require(s.articleMatch("ab",".*"),".*");t.require(s.articleMatch("aab","c*a*b"),"c*a*b");t.require(!s.articleMatch("aa","a"),"a");t.require(!s.articleMatch("mississippi","mis*is*p*."),"miss");t.require(!s.articleMatch("ab",".*c"),"c");return t.finish();}
