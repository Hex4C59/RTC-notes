#include <string>
#include <cctype>

class Solution {
public:
    bool isPalindrome(std::string s) {

        int left = 0;
        int right = static_cast<int>(s.size()) - 1;
        while (left < right) {
            unsigned char front = static_cast<unsigned char>(s[left]);
            unsigned char back = static_cast<unsigned char>(s[right]);
            if (!std::isalnum(front)) {
                ++left;
            } else if (!std::isalnum(back)) {
                --right;
            } else {
                if (std::tolower(front) != std::tolower(back)) return false;
                ++left;
                --right;
            }
        }
        return true;
    }
};
