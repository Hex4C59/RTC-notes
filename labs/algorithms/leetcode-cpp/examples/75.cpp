#include "../submit/75.hpp"
#include <iostream>

int main() {
    std::vector<int> values{2, 0, 2, 1, 0};
    Solution().sortColors(values);
    for (int value : values)
        std::cout << value << '\n';
}
