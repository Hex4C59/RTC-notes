#include "../submit/OF08.hpp"
#include <iostream>
int main(){ParentNode a(2),b(1),c(3);a.left=&b;a.right=&c;b.parent=&a;c.parent=&a;std::cout<<Solution().nextNode(&b)->value<<"\n";}
