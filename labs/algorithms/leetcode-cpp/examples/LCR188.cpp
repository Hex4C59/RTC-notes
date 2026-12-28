#include "../submit/LCR188.hpp"
#include <iostream>

int main() {
    std::vector<int> values{8, 2, 5, 1, 6};
    std::cout << std::boolalpha << Solution().bestTiming(values) << '\n';
}
