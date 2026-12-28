#include <string>
#include <vector>

class Solution {
public:
    bool wordBreak(std::string s, std::vector<std::string>& wordDict) {
        std::vector<bool> possible(s.size() + 1, false);
        possible[0] = true;
        for (std::size_t end = 1; end <= s.size(); ++end) {
            for (const auto& word : wordDict) {
                if (word.size() > end) continue;
                std::size_t start = end - word.size();
                if (possible[start] && s.compare(start, word.size(), word) == 0) {
                    possible[end] = true;
                    break;
                }
            }
        }
        return possible[s.size()];
    }
};
