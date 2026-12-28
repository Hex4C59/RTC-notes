#include "../submit/ENG01.hpp"
#include <iostream>
int main(){ByteRingBuffer b(2);b.push(7);b.push(8);unsigned char x=0;b.pop(x);std::cout<<int(x)<<"\n";}
