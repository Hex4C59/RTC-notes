#include "../submit/LCR161.hpp"
#include <iostream>

int main() {
    std::vector<int> values{-3, 4, -1, 3, -5};
    std::cout << std::boolalpha << Solution().maxSales(values) << '\n';
}
