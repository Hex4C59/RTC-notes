#include "../submit/207.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> requirements{{1, 0}, {2, 1}, {1, 2}};
    std::cout << std::boolalpha << Solution().canFinish(3, requirements) << '\n';
}
