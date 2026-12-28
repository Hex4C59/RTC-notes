#include <vector>

class Solution {
public:
    std::vector<int> spiralOrder(std::vector<std::vector<int>>& matrix) {

        int top = 0;
        int bottom = static_cast<int>(matrix.size()) - 1;
        int left = 0;
        int right = static_cast<int>(matrix.front().size()) - 1;
        std::vector<int> order;
        while (top <= bottom && left <= right) {
            for (int col = left; col <= right; ++col)
                order.push_back(matrix[top][col]);
            ++top;
            for (int row = top; row <= bottom; ++row)
                order.push_back(matrix[row][right]);
            --right;
            if (top <= bottom) {
                for (int col = right; col >= left; --col)
                    order.push_back(matrix[bottom][col]);
                --bottom;
            }
            if (left <= right) {
                for (int row = bottom; row >= top; --row)
                    order.push_back(matrix[row][left]);
                ++left;
            }
        }
        return order;
    }
};
