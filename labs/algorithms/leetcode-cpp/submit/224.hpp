#include <string>
#include <vector>

class Solution {
public:
    int calculate(std::string s) {
        struct Frame {
            long long subtotal;
            int sign;
        };
        std::vector<Frame> pending;
        long long subtotal = 0;
        int sign = 1;
        std::size_t i = 0;
        while (i < s.size()) {
            char symbol = s[i];
            if (symbol >= '0' && symbol <= '9') {
                long long number = 0;
                while (i < s.size() && s[i] >= '0' && s[i] <= '9') {
                    number = number * 10 + (s[i] - '0');
                    ++i;
                }
                subtotal += sign * number;
                continue;
            }
            if (symbol == '+' || symbol == '-') {
                sign = (symbol == '+') ? 1 : -1;
            } else if (symbol == '(') {
                pending.push_back({subtotal, sign});
                subtotal = 0;
                sign = 1;
            } else if (symbol == ')') {
                Frame outer = pending.back();
                pending.pop_back();
                subtotal = outer.subtotal + outer.sign * subtotal;
            }
            ++i;
        }
        return static_cast<int>(subtotal);
    }
};
