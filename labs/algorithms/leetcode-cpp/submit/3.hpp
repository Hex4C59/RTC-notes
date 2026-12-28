#include <algorithm>
#include <array>
#include <string>

class Solution {
public:
    int lengthOfLongestSubstring(std::string s) {

        std::array<int, 256> lastSeen;
        lastSeen.fill(-1);
        int left = 0;
        int best = 0;
        for (int right = 0; right < static_cast<int>(s.size()); ++right) {
            unsigned char c = static_cast<unsigned char>(s[right]);
            left = std::max(left, lastSeen[c] + 1);
            lastSeen[c] = right;
            int length = right - left + 1;
            best = std::max(best, length);
        }
        return best;
    }
};
