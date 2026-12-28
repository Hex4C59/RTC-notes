#include <string>

class Solution {
public:
    bool isSubsequence(std::string s, std::string t) {

        std::size_t wanted = 0;
        for (char letter : t) {
            if (wanted == s.size()) break;
            if (letter == s[wanted]) ++wanted;
        }
        return wanted == s.size();
    }
};
