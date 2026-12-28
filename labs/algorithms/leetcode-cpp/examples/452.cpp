#include "../submit/452.hpp"
#include <iostream>

int main() {
    std::vector<std::vector<int>> ranges{{5, 8}, {1, 3}, {3, 6}, {7, 9}};
    std::cout << Solution().findMinArrowShots(ranges) << '\n';
}
