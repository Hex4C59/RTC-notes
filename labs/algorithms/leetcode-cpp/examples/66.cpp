#include "../submit/66.hpp"
#include <iostream>

int main() {
    std::vector<int> values{1, 9, 9};
    auto result = Solution().plusOne(values);
    for (int value : result)
        std::cout << value << '\n';
}
