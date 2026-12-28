#include <vector>

class Solution {
public:
    bool searchMatrix(std::vector<std::vector<int>>& matrix, int target) {

        int cols = static_cast<int>(matrix.front().size());
        int left = 0;
        int right = static_cast<int>(matrix.size()) * cols;
        while (left < right) {
            int mid = left + (right - left) / 2;
            int value = matrix[mid / cols][mid % cols];
            if (value == target) return true;
            if (value < target)
                left = mid + 1;
            else
                right = mid;
        }
        return false;
    }
};
