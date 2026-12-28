#include "../submit/238.hpp"
#include <iostream>

int main() {
    std::vector<int> values{2, 0, 3, 4};
    auto result = Solution().productExceptSelf(values);
    for (int value : result)
        std::cout << value << '\n';
}
