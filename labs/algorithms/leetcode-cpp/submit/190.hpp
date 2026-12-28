#include <cstdint>

class Solution {
public:
    int reverseBits(int n) {
        std::uint32_t bits = static_cast<std::uint32_t>(n);
        std::uint32_t reversed = 0;
        for (int step = 0; step < 32; ++step) {
            std::uint32_t last = bits & 1u;
            reversed = (reversed << 1) | last;
            bits >>= 1;
        }
        return static_cast<int>(reversed);
    }
};
