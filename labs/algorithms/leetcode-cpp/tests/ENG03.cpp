#include "../submit/ENG03.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);using C=std::chrono::steady_clock;SlidingWindowLimiter l(2,std::chrono::milliseconds(100));auto z=C::time_point{};t.require(l.allow(z),"1");t.require(l.allow(z),"2");t.require(!l.allow(z),"3");t.require(l.allow(z+std::chrono::milliseconds(100)),"expired");return t.finish();}
