#include "../submit/LCR166.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> frame{{2, 4, 1}, {3, 1, 2}, {8, 1, 3}};
    std::cout << Solution().jewelleryValue(frame) << '\n';
}
