#include <algorithm>
#include <string>

class Solution {
public:
    std::string reverseWords(std::string s) {

        int n = static_cast<int>(s.size());
        int read = 0;
        int write = 0;
        while (read < n) {
            while (read < n && s[read] == ' ')
                ++read;
            if (read == n) break;
            if (write > 0) s[write++] = ' ';
            while (read < n && s[read] != ' ') {
                s[write] = s[read];
                ++write;
                ++read;
            }
        }
        s.resize(write);
        std::reverse(s.begin(), s.end());
        int start = 0;
        for (int stop = 0; stop <= write; ++stop) {
            if (stop == write || s[stop] == ' ') {
                std::reverse(s.begin() + start, s.begin() + stop);
                start = stop + 1;
            }
        }
        return s;
    }
};
