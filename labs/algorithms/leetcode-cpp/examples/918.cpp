#include "../submit/918.hpp"
#include <iostream>

int main() {
    std::vector<int> values{6, -7, 4, 2};
    std::cout << std::boolalpha << Solution().maxSubarraySumCircular(values) << '\n';
}
