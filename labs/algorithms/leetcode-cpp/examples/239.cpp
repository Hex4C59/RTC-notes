#include "../submit/239.hpp"
#include <iostream>

int main() {
    std::vector<int> values{4, 2, 3, 1, 5};
    for (int best : Solution().maxSlidingWindow(values, 3))
        std::cout << best << '\n';
}
