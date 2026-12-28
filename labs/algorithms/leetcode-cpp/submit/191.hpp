#include <cstdint>

class Solution {
public:
    int hammingWeight(int n) {
        std::uint32_t remaining = static_cast<std::uint32_t>(n);
        int count = 0;
        while (remaining != 0) {
            remaining = remaining & (remaining - 1);
            ++count;
        }
        return count;
    }
};
