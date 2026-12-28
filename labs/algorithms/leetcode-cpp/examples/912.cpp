#include "../submit/912.hpp"
#include <iostream>

int main() {

    std::vector<int> values{2, 5, 3, 1, 4};
    for (int x : Solution().sortArray(values))
        std::cout << x << '\n';
}
