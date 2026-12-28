#include "../submit/ENG03.hpp"
#include <iostream>
int main(){using C=std::chrono::steady_clock;SlidingWindowLimiter l(2,std::chrono::milliseconds(100));auto t=C::time_point{};std::cout<<l.allow(t)<<l.allow(t)<<l.allow(t)<<"\n";}
