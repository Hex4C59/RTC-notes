#include "../submit/OF18.hpp"
#include <iostream>
int main(){ListNode a(1),b(2),c(3);a.next=&b;b.next=&c;Solution().deleteNode(&b);std::cout<<a.value<<b.value<<(b.next==nullptr)<<"\n";}
