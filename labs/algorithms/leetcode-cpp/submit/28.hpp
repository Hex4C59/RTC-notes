#include <string>
#include <vector>

class Solution {
public:
    int strStr(std::string haystack, std::string needle) {

        int length = static_cast<int>(needle.size());
        std::vector<int> border(length, 0);
        int matched = 0;
        for (int i = 1; i < length; ++i) {
            while (matched > 0 && needle[i] != needle[matched]) {
                matched = border[matched - 1];
            }
            if (needle[i] == needle[matched]) ++matched;
            border[i] = matched;
        }
        matched = 0;
        for (int i = 0; i < static_cast<int>(haystack.size()); ++i) {
            while (matched > 0 && haystack[i] != needle[matched]) {
                matched = border[matched - 1];
            }
            if (haystack[i] == needle[matched]) ++matched;
            if (matched == length) return i - length + 1;
        }
        return -1;
    }
};
