#include "../submit/122.hpp"
#include <iostream>

int main() {
    std::vector<int> values{2, 5, 3, 6, 7};
    std::cout << std::boolalpha << Solution().maxProfit(values) << '\n';
}
