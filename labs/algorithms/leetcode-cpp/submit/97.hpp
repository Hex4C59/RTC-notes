#include <string>
#include <vector>

class Solution {
public:
    bool isInterleave(std::string s1, std::string s2, std::string s3) {
        if (s1.size() + s2.size() != s3.size()) return false;
        std::vector<bool> possible(s2.size() + 1, false);
        possible[0] = true;
        for (std::size_t row = 0; row <= s1.size(); ++row) {
            for (std::size_t col = 0; col <= s2.size(); ++col) {
                if (row == 0 && col == 0) continue;
                char target = s3[row + col - 1];
                bool fromFirst = row > 0 && possible[col] && s1[row - 1] == target;
                bool fromSecond = col > 0 && possible[col - 1] && s2[col - 1] == target;
                possible[col] = fromFirst || fromSecond;
            }
        }
        return possible.back();
    }
};
