#include "../submit/LCR183.hpp"
#include <iostream>

int main() {

    std::vector<int> heights{5, 5, 2, 4, 1, 6};
    for (int value : Solution().maxAltitude(heights, 3))
        std::cout << value << '\n';
}
