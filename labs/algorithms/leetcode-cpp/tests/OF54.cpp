#include "../submit/OF54.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);TreeNode a(5),b(3),c(7),d(2),e(4),f(6),g(8);a.left=&b;a.right=&c;b.left=&d;b.right=&e;c.left=&f;c.right=&g;Solution s;t.eq(s.kthLargest(&a,1),8,"k1");t.eq(s.kthLargest(&a,4),5,"k4");return t.finish();}
