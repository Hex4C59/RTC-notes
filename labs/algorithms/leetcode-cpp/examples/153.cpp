#include "../submit/153.hpp"
#include <iostream>

int main() {
    std::vector<int> values{5, 7, 9, 1, 3};
    std::cout << std::boolalpha << Solution().findMin(values) << '\n';
}
