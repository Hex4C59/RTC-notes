#include "../submit/547.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> connected{{1, 1, 0, 0, 0},
                                            {1, 1, 1, 0, 0},
                                            {0, 1, 1, 0, 0},
                                            {0, 0, 0, 1, 1},
                                            {0, 0, 0, 1, 1}};
    std::cout << Solution().findCircleNum(connected) << '\n';
}
