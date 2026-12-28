#include "../submit/LCR158.hpp"
#include <iostream>

int main() {
    std::vector<int> values{8, 4, 8, 1, 8, 8, 3};
    std::cout << std::boolalpha << Solution().inventoryManagement(values) << '\n';
}
