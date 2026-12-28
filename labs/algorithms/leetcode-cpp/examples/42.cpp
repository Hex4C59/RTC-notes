#include "../submit/42.hpp"
#include <iostream>

int main() {
    std::vector<int> values{2, 0, 3, 1, 2};
    std::cout << std::boolalpha << Solution().trap(values) << '\n';
}
