#include "../submit/LCR128.hpp"
#include <iostream>

int main() {
    std::vector<int> values{3, 3, 3, 1, 3};
    std::cout << std::boolalpha << Solution().inventoryManagement(values) << '\n';
}
