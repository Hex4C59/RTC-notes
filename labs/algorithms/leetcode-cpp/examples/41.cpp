#include "../submit/41.hpp"
#include <iostream>

int main() {
    std::vector<int> values{3, 4, -1, 1};
    std::cout << std::boolalpha << Solution().firstMissingPositive(values) << '\n';
}
