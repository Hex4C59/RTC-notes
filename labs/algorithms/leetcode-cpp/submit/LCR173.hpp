#include <vector>

class Solution {
public:
    int takeAttendance(std::vector<int>& records) {
        int left = 0;
        int right = static_cast<int>(records.size());
        while (left < right) {
            int middle = left + (right - left) / 2;
            if (records[middle] == middle)
                left = middle + 1;
            else
                right = middle;
        }
        return left;
    }
};
