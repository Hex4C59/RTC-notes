#include "../submit/LCR146.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> array{{1, 2, 3, 4}, {5, 6, 7, 8}, {9, 10, 11, 12}};
    for (int value : Solution().spiralArray(array))
        std::cout << value << '\n';
}
