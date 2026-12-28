#include "../submit/OF68.hpp"
#include <iostream>
int main(){TreeNode a(1),b(2),c(3);a.left=&b;a.right=&c;std::cout<<Solution().lowestCommonAncestor(&a,&b,&c)->value<<"\n";}
