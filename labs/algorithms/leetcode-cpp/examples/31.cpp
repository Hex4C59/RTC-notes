#include "../submit/31.hpp"
#include <iostream>

int main() {
    std::vector<int> values{1, 3, 2};
    Solution().nextPermutation(values);
    for (int value : values)
        std::cout << value << '\n';
}
