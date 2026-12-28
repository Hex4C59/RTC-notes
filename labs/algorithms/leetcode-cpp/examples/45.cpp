#include "../submit/45.hpp"
#include <iostream>

int main() {
    std::vector<int> values{2, 3, 1, 1, 4};
    std::cout << std::boolalpha << Solution().jump(values) << '\n';
}
