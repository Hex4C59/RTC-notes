#include <string>
#include <vector>

class Solution {
public:
    std::string longestCommonPrefix(std::vector<std::string>& strs) {

        const std::string& first = strs.front();
        for (std::size_t col = 0; col < first.size(); ++col) {
            for (std::size_t row = 1; row < strs.size(); ++row) {
                if (col >= strs[row].size() || strs[row][col] != first[col]) {
                    return first.substr(0, col);
                }
            }
        }
        return first;
    }
};
