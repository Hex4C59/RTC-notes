#include "../submit/210.hpp"
#include <iostream>

int main() {
    std::vector<std::vector<int>> requirements{{2, 0}, {2, 1}, {3, 2}};
    for (int course : Solution().findOrder(4, requirements))
        std::cout << course << '\n';
}
