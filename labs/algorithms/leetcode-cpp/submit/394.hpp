#include <string>
#include <vector>
#include <utility>

class Solution {
public:
    std::string decodeString(std::string s) {
        struct Frame {
            std::string prefix;
            int times;
        };
        std::vector<Frame> pending;
        std::string current;
        int count = 0;
        for (char symbol : s) {
            if (symbol >= '0' && symbol <= '9') {
                count = count * 10 + (symbol - '0');
            } else if (symbol == '[') {
                pending.push_back({std::move(current), count});
                current.clear();
                count = 0;
            } else if (symbol == ']') {
                Frame outer = std::move(pending.back());
                pending.pop_back();
                for (int copy = 0; copy < outer.times; ++copy) {
                    outer.prefix += current;
                }
                current = std::move(outer.prefix);
            } else {
                current += symbol;
            }
        }
        return current;
    }
};
