#include <algorithm>
#include <string>
#include <vector>

class Solution {
public:
    int longestValidParentheses(std::string s) {
        int n = static_cast<int>(s.size());
        std::vector<int> ending(n, 0);
        int best = 0;
        for (int i = 1; i < n; ++i) {
            if (s[i] == ')') {
                int inside = ending[i - 1];
                int open = i - inside - 1;
                if (open < 0 || s[open] != '(') continue;
                int before = open > 0 ? ending[open - 1] : 0;
                ending[i] = before + 2 + inside;
                best = std::max(best, ending[i]);
            }
        }
        return best;
    }
};
