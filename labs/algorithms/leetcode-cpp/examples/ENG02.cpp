#include "../submit/ENG02.hpp"
#include <iostream>
int main(){CloseableBlockingQueue<int> q(2);q.push(7,std::chrono::milliseconds(1));std::cout<<*q.pop(std::chrono::milliseconds(1))<<"\n";}
