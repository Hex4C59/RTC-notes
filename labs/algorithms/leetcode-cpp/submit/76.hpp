#include <array>
#include <string>

class Solution {
public:
    std::string minWindow(std::string s, std::string t) {

        std::array<int, 128> need{};
        for (unsigned char letter : t)
            ++need[letter];
        int missing = static_cast<int>(t.size());
        int n = static_cast<int>(s.size());
        int bestStart = 0;
        int bestLength = n + 1;
        int left = 0;
        for (int right = 0; right < n; ++right) {
            unsigned char added = s[right];
            if (need[added] > 0) --missing;
            --need[added];
            while (missing == 0) {
                int length = right - left + 1;
                if (length < bestLength) {
                    bestLength = length;
                    bestStart = left;
                }
                unsigned char removed = s[left];
                ++need[removed];
                if (need[removed] > 0) ++missing;
                ++left;
            }
        }
        if (bestLength == n + 1) return "";
        return s.substr(bestStart, bestLength);
    }
};
