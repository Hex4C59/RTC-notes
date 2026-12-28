#include "../submit/OF68.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);TreeNode a(3),b(5),c(1),d(6),e(2),f(0),g(8);a.left=&b;a.right=&c;b.left=&d;b.right=&e;c.left=&f;c.right=&g;Solution s;t.eq(s.lowestCommonAncestor(&a,&d,&e)->value,5,"left");t.eq(s.lowestCommonAncestor(&a,&d,&g)->value,3,"root");return t.finish();}
