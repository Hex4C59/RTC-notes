#include "../submit/LCR138.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);Solution s;for(auto x:{"2"," 0.1 ","-90E3","3.",".1","2e0"})t.require(s.validNumber(x),x);for(auto x:{"abc","1a","1e","e3",".","  ","+.","--1"})t.require(!s.validNumber(x),x);return t.finish();}
