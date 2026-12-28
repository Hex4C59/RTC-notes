#include <vector>

class Solution {
public:
    std::vector<int> spiralArray(std::vector<std::vector<int>>& array) {
        std::vector<int> order;
        if (array.empty() || array.front().empty()) return order;
        int top = 0, bottom = static_cast<int>(array.size());
        int left = 0, right = static_cast<int>(array.front().size());
        while (top < bottom && left < right) {
            for (int col = left; col < right; ++col)
                order.push_back(array[top][col]);
            ++top;
            if (top == bottom) break;
            --right;
            for (int row = top; row < bottom; ++row)
                order.push_back(array[row][right]);
            if (left == right) break;
            --bottom;
            for (int col = right - 1; col >= left; --col)
                order.push_back(array[bottom][col]);
            for (int row = bottom - 1; row >= top; --row)
                order.push_back(array[row][left]);
            ++left;
        }
        return order;
    }
};
