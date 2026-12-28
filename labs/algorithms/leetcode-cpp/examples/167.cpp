#include "../submit/167.hpp"
#include <iostream>

int main() {

    std::vector<int> numbers{1, 2, 4, 8, 10};
    auto answer = Solution().twoSum(numbers, 6);
    std::cout << answer[0] << ' ' << answer[1] << '\n';
}
