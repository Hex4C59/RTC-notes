#include "../submit/704.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{-4, 0, 3, 6, 7, 12};
    Solution solver;
    std::cout << solver.search(nums, 6) << ' ' << solver.search(nums, 5) << '\n';
}
