#include "../submit/ENG05.hpp"
#include <iostream>
int main(){TopK q(3);for(int x:{1,7,3,9})q.add(x);for(int x:q.values())std::cout<<x<<" ";std::cout<<"\n";}
