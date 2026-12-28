#include "../submit/OF02.hpp"
#include <iostream>
int main(){std::cout<<(&Singleton::instance()==&Singleton::instance())<<"\n";}
