#include <algorithm>
#include <string>
#include <vector>

class Solution {
public:
    int longestPalindromeSubseq(std::string s) {
        int n = static_cast<int>(s.size());
        std::vector<int> length(n, 0);
        for (int left = n - 1; left >= 0; --left) {
            length[left] = 1;
            int inside = 0;
            for (int right = left + 1; right < n; ++right) {
                int below = length[right];
                if (s[left] == s[right]) {
                    length[right] = inside + 2;
                } else {
                    length[right] = std::max(below, length[right - 1]);
                }
                inside = below;
            }
        }
        return length[n - 1];
    }
};
