#include <string>

class Solution {
public:
    int romanToInt(std::string s) {

        auto value = [](char symbol) {
            switch (symbol) {
            case 'I':
                return 1;
            case 'V':
                return 5;
            case 'X':
                return 10;
            case 'L':
                return 50;
            case 'C':
                return 100;
            case 'D':
                return 500;
            default:
                return 1000;
            }
        };
        int total = 0;
        for (std::size_t i = 0; i < s.size(); ++i) {
            int current = value(s[i]);
            if (i + 1 < s.size() && current < value(s[i + 1])) {
                total -= current;
            } else {
                total += current;
            }
        }
        return total;
    }
};
