#include "../submit/4.hpp"
#include <iostream>

int main() {
    std::vector<int> a{1, 2}, b{3, 4, 6, 7};
    std::cout << Solution().findMedianSortedArrays(a, b) << '\n';
}
