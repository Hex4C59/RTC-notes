#include "../submit/743.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> times{
        {1, 2, 8}, {1, 3, 2}, {3, 2, 1}, {2, 4, 3}, {3, 4, 9}};
    std::cout << Solution().networkDelayTime(times, 4, 1) << '\n';
}
