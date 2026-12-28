#include "../submit/OF18.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);ListNode a(1),b(2),c(3);a.next=&b;b.next=&c;Solution().deleteNode(&b);t.eq(a.next->value,3,"link");t.eq(b.next,nullptr,"tail");return t.finish();}
