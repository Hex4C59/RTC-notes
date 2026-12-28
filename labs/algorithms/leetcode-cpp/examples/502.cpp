#include "../submit/502.hpp"
#include <iostream>

int main() {
    std::vector<int> profits{1, 4, 2, 6}, capital{0, 3, 0, 5};
    std::cout << Solution().findMaximizedCapital(2, 1, profits, capital) << '\n';
}
