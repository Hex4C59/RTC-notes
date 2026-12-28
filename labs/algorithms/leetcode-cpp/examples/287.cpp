#include "../submit/287.hpp"
#include <iostream>

int main() {
    std::vector<int> values{1, 3, 4, 2, 2};
    std::cout << std::boolalpha << Solution().findDuplicate(values) << '\n';
}
