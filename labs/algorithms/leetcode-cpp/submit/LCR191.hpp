#include <vector>

class Solution {
public:
    std::vector<int> statisticalResult(std::vector<int>& arrayA) {
        std::vector<int> result(arrayA.size(), 1);
        int prefix = 1;
        for (std::size_t i = 0; i < arrayA.size(); ++i) {
            result[i] = prefix;
            prefix *= arrayA[i];
        }
        int suffix = 1;
        for (std::size_t i = arrayA.size(); i > 0; --i) {
            std::size_t index = i - 1;
            result[index] *= suffix;
            suffix *= arrayA[index];
        }
        return result;
    }
};
