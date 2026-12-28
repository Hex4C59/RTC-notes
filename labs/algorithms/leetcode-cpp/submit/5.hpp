#include <string>
#include <vector>

class Solution {
public:
    std::string longestPalindrome(std::string s) {
        int n = static_cast<int>(s.size());
        std::vector<bool> palindrome(n, false);
        int bestStart = 0;
        int bestLength = 1;
        for (int left = n - 1; left >= 0; --left) {
            for (int right = n - 1; right >= left; --right) {
                bool same = s[left] == s[right];
                bool inside = right - left < 2 || palindrome[right - 1];
                palindrome[right] = same && inside;
                int length = right - left + 1;
                if (palindrome[right] && length > bestLength) {
                    bestStart = left;
                    bestLength = length;
                }
            }
        }
        return s.substr(bestStart, bestLength);
    }
};
