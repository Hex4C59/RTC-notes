#include "../submit/416.hpp"
#include <iostream>

int main() {
    std::vector<int> values{1, 2, 5};
    std::cout << std::boolalpha << Solution().canPartition(values) << '\n';
}
