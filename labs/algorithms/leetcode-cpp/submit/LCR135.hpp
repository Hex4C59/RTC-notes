#include <limits>
#include <stdexcept>
#include <vector>

class Solution {
public:
    std::vector<int> countNumbers(int cnt) {
        int last = 0;
        for (int place = 0; place < cnt; ++place) {
            if (last > (std::numeric_limits<int>::max() - 9) / 10) {
                throw std::overflow_error("result cannot fit in int");
            }
            last = last * 10 + 9;
        }
        std::vector<int> values(last);
        for (int index = 0; index < last; ++index) {
            values[index] = index + 1;
        }
        return values;
    }
};
