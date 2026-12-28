#include "../submit/137.hpp"
#include <iostream>

int main() {
    std::vector<int> values{5, 2, 5, 5};
    std::cout << std::boolalpha << Solution().singleNumber(values) << '\n';
}
