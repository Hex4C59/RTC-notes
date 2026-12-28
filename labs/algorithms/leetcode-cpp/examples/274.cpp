#include "../submit/274.hpp"
#include <iostream>

int main() {
    std::vector<int> values{3, 0, 6, 1, 5};
    std::cout << std::boolalpha << Solution().hIndex(values) << '\n';
}
