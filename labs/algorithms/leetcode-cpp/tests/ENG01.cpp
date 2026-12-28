#include "../submit/ENG01.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);ByteRingBuffer b(2);t.require(b.push(1),"p1");t.require(b.push(2),"p2");t.require(!b.push(3),"full");unsigned char x;t.require(b.pop(x)&&x==1,"fifo1");t.require(b.push(3),"wrap");t.require(b.pop(x)&&x==2,"fifo2");t.require(b.pop(x)&&x==3,"fifo3");return t.finish();}
