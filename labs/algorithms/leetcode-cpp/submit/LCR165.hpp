#include <cstddef>
#include <string>

class Solution {
public:
    int crackNumber(int ciphertext) {
        std::string digits = std::to_string(ciphertext);
        int twoBack = 1;
        int oneBack = 1;
        for (std::size_t end = 1; end < digits.size(); ++end) {
            int pairValue = (digits[end - 1] - '0') * 10 + (digits[end] - '0');
            int ways = oneBack;
            if (10 <= pairValue && pairValue <= 25) ways += twoBack;
            twoBack = oneBack;
            oneBack = ways;
        }
        return oneBack;
    }
};
