#include <cstdint>
class Solution {
public:
    int encryptionCalculate(int dataA, int dataB) {
        std::uint32_t a=static_cast<std::uint32_t>(dataA);
        std::uint32_t b=static_cast<std::uint32_t>(dataB);
        while(b!=0){std::uint32_t carry=(a&b)<<1; a^=b; b=carry;}
        return static_cast<std::int32_t>(a);
    }
};
