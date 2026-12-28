#include "../submit/56.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> intervals{{5, 7}, {1, 4}, {2, 3}, {4, 5}, {9, 9}};
    auto merged = Solution().merge(intervals);
    for (const auto& interval : merged)
        std::cout << interval[0] << ' ' << interval[1] << '\n';
}
