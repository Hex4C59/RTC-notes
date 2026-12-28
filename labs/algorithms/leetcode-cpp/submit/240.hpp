#include <vector>

class Solution {
public:
    bool searchMatrix(std::vector<std::vector<int>>& matrix, int target) {

        int rows = static_cast<int>(matrix.size());
        int row = 0;
        int col = static_cast<int>(matrix.front().size()) - 1;
        while (row < rows && col >= 0) {
            int value = matrix[row][col];
            if (value == target) return true;
            if (value > target)
                --col;
            else
                ++row;
        }
        return false;
    }
};
