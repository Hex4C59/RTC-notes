#include "../submit/739.hpp"
#include <iostream>

int main() {
    std::vector<int> values{72, 70, 70, 73, 71};
    auto result = Solution().dailyTemperatures(values);
    for (int value : result)
        std::cout << value << '\n';
}
