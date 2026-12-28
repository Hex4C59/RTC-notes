#include <vector>
#include <cstdint>

class Solution {
public:
    int singleNumber(std::vector<int>& nums) {
        long long result = 0;
        for (int bit = 0; bit < 32; ++bit) {
            int ones = 0;
            for (int value : nums) {
                std::uint32_t bits = static_cast<std::uint32_t>(value);
                ones += static_cast<int>((bits >> bit) & 1u);
            }
            if (ones % 3 == 1) {
                long long weight = 1LL << bit;
                if (bit == 31)
                    result -= weight;
                else
                    result += weight;
            }
        }
        return static_cast<int>(result);
    }
};
