#include "../submit/11.hpp"
#include <iostream>

int main() {
    std::vector<int> values{2, 0, 3, 1, 2};
    std::cout << std::boolalpha << Solution().maxArea(values) << '\n';
}
