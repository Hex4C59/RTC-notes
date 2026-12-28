#include "../submit/LCR152.hpp"
#include <iostream>

int main() {
    std::vector<int> values{2, 6, 4, 9, 7};
    std::cout << std::boolalpha << Solution().verifyTreeOrder(values) << '\n';
}
