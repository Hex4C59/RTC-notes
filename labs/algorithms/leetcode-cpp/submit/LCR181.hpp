#include <string>

class Solution {
public:
    std::string reverseMessage(std::string message) {
        std::string result;
        std::size_t end = message.size();
        while (end > 0) {
            while (end > 0 && message[end - 1] == ' ')
                --end;
            if (end == 0) break;
            std::size_t begin = end;
            while (begin > 0 && message[begin - 1] != ' ')
                --begin;
            if (!result.empty()) result.push_back(' ');
            result.append(message, begin, end - begin);
            end = begin;
        }
        return result;
    }
};
