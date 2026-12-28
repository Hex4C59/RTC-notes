#include "../submit/OF08.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);ParentNode a(2),b(1),c(3);a.left=&b;a.right=&c;b.parent=&a;c.parent=&a;Solution s;t.eq(s.nextNode(&b)->value,2,"left");t.eq(s.nextNode(&c),nullptr,"last");return t.finish();}
