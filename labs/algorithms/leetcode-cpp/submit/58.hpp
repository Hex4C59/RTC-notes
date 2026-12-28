#include <string>

class Solution {
public:
    int lengthOfLastWord(std::string s) {

        int end = static_cast<int>(s.size());
        while (end > 0 && s[end - 1] == ' ') {
            --end;
        }
        int start = end;
        while (start > 0 && s[start - 1] != ' ') {
            --start;
        }
        return end - start;
    }
};
