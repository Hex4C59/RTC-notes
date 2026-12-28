#include "../submit/ENG04.hpp"
#include <iostream>
int main(){ManualTimerQueue q;int x=0;q.schedule(10,[&]{x=7;});q.runDue(10);std::cout<<x<<"\n";}
