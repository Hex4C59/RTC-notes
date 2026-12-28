#include "../submit/228.hpp"
#include <iostream>

int main() {

    std::vector<int> numbers{-2, -1, 0, 3, 5, 6};
    for (const auto& segment : Solution().summaryRanges(numbers))
        std::cout << segment << '\n';
}
