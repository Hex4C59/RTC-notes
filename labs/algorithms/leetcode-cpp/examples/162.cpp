#include "../submit/162.hpp"
#include <iostream>

int main() {
    std::vector<int> values{1, 4, 2, 3, 6, 5};
    std::cout << Solution().findPeakElement(values) << '\n';
}
