#include <cstdint>
#include <algorithm>
#include <vector>

class Solution {
public:
    std::vector<int> sockCollocation(std::vector<int>& sockets) {
        std::uint32_t xorAll = 0;
        for (int value : sockets)
            xorAll ^= static_cast<std::uint32_t>(value);
        std::uint32_t bit = xorAll & (0u - xorAll);
        int first = 0, second = 0;
        for (int value : sockets) {
            if ((static_cast<std::uint32_t>(value) & bit) == 0)
                first ^= value;
            else
                second ^= value;
        }
        return {first, second};
    }
};
