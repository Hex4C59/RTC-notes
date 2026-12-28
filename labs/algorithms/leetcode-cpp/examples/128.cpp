#include "../submit/128.hpp"
#include <iostream>

int main() {
    std::vector<int> values{8, 3, 1, 2, 2, 9};
    std::cout << std::boolalpha << Solution().longestConsecutive(values) << '\n';
}
