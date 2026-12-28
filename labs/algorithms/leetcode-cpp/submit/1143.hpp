#include <algorithm>
#include <string>
#include <vector>

class Solution {
public:
    int longestCommonSubsequence(std::string text1, std::string text2) {
        std::vector<int> length(text2.size() + 1, 0);
        for (char first : text1) {
            int diagonal = 0;
            for (std::size_t col = 1; col <= text2.size(); ++col) {
                int above = length[col];
                if (first == text2[col - 1]) {
                    length[col] = diagonal + 1;
                } else {
                    length[col] = std::max(above, length[col - 1]);
                }
                diagonal = above;
            }
        }
        return length.back();
    }
};
