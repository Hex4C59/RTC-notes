#include "../submit/LCR172.hpp"
#include <iostream>

int main() {

    std::vector<int> scores{1, 3, 3, 3, 7};
    std::cout << Solution().countTarget(scores, 3) << '\n';
}
