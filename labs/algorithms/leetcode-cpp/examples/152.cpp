#include "../submit/152.hpp"
#include <iostream>

int main() {
    std::vector<int> values{-2, 3, -4};
    std::cout << std::boolalpha << Solution().maxProduct(values) << '\n';
}
