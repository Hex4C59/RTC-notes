#include <string>
#include <vector>

class Solution {
public:
    bool isValid(std::string s) {

        std::vector<char> pending;
        for (char bracket : s) {
            if (bracket == '(') {
                pending.push_back(')');
            } else if (bracket == '[') {
                pending.push_back(']');
            } else if (bracket == '{') {
                pending.push_back('}');
            } else {
                if (pending.empty() || pending.back() != bracket) return false;
                pending.pop_back();
            }
        }
        return pending.empty();
    }
};
