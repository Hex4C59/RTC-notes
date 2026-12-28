#include <vector>

class Solution {
public:
    void setZeroes(std::vector<std::vector<int>>& matrix) {

        int rows = static_cast<int>(matrix.size());
        int cols = static_cast<int>(matrix.front().size());
        bool firstRow = false;
        bool firstCol = false;
        for (int col = 0; col < cols; ++col) {
            if (matrix[0][col] == 0) firstRow = true;
        }
        for (int row = 0; row < rows; ++row) {
            if (matrix[row][0] == 0) firstCol = true;
        }
        for (int row = 1; row < rows; ++row) {
            for (int col = 1; col < cols; ++col) {
                if (matrix[row][col] == 0) {
                    matrix[row][0] = 0;
                    matrix[0][col] = 0;
                }
            }
        }
        for (int row = 1; row < rows; ++row) {
            for (int col = 1; col < cols; ++col) {
                if (matrix[row][0] == 0 || matrix[0][col] == 0) matrix[row][col] = 0;
            }
        }
        if (firstRow) {
            for (int col = 0; col < cols; ++col)
                matrix[0][col] = 0;
        }
        if (firstCol) {
            for (int row = 0; row < rows; ++row)
                matrix[row][0] = 0;
        }
    }
};
