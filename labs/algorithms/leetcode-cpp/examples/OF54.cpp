#include "../submit/OF54.hpp"
#include <iostream>
int main(){TreeNode a(2),b(1),c(3);a.left=&b;a.right=&c;std::cout<<Solution().kthLargest(&a,1)<<"\n";}
