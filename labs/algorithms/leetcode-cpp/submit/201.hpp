#include <cstdint>

class Solution {
public:
    int rangeBitwiseAnd(int left, int right) {
        std::uint32_t low = static_cast<std::uint32_t>(left);
        std::uint32_t high = static_cast<std::uint32_t>(right);
        int removed = 0;
        while (low != high) {
            low >>= 1;
            high >>= 1;
            ++removed;
        }
        return static_cast<int>(low << removed);
    }
};
