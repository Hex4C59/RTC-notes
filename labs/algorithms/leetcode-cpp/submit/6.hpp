#include <string>
#include <vector>

class Solution {
public:
    std::string convert(std::string s, int numRows) {

        if (numRows == 1 || numRows >= static_cast<int>(s.size())) return s;
        std::vector<std::string> rows(numRows);
        int row = 0;
        int step = 1;
        for (char letter : s) {
            rows[row].push_back(letter);
            if (row == 0)
                step = 1;
            else if (row == numRows - 1)
                step = -1;
            row += step;
        }
        std::string result;
        result.reserve(s.size());
        for (const auto& line : rows)
            result += line;
        return result;
    }
};
