#include "../submit/135.hpp"
#include <iostream>

int main() {
    std::vector<int> values{1, 2, 4, 3, 2, 2};
    std::cout << std::boolalpha << Solution().candy(values) << '\n';
}
