#include "../submit/84.hpp"
#include <iostream>

int main() {
    std::vector<int> values{2, 1, 3, 3, 2};
    std::cout << std::boolalpha << Solution().largestRectangleArea(values) << '\n';
}
