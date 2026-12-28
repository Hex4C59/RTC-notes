#include "../submit/300.hpp"
#include <iostream>

int main() {

    std::vector<int> values{3, 5, 2, 4, 6, 1};
    Solution solver;
    std::cout << solver.lengthByEnding(values) << ' ' << solver.lengthOfLIS(values) << '\n';
}
