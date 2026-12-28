#include "../submit/149.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> points{{1, 1}, {-1, -1}, {3, 3}, {1, 4}};
    std::cout << Solution().maxPoints(points) << '\n';
}
