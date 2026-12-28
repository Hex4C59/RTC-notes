#include "../submit/55.hpp"
#include <iostream>

int main() {
    std::vector<int> values{2, 0, 1, 0, 4};
    std::cout << std::boolalpha << Solution().canJump(values) << '\n';
}
