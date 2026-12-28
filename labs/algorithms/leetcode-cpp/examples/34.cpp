#include "../submit/34.hpp"
#include <iostream>

int main() {
    std::vector<int> numbers{1, 3, 3, 3, 8};
    auto answer = Solution().searchRange(numbers, 3);
    std::cout << answer[0] << ' ' << answer[1] << '\n';
}
