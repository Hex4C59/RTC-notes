#include "../submit/LCR170.hpp"
#include <iostream>

int main() {
    std::vector<int> values{4, 1, 3, 2};
    std::cout << std::boolalpha << Solution().reversePairs(values) << '\n';
}
