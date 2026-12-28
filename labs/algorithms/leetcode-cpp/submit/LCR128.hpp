#include <vector>

class Solution {
public:
    int inventoryManagement(std::vector<int>& stock) {
        int left = 0;
        int right = static_cast<int>(stock.size()) - 1;
        while (left < right) {
            int middle = left + (right - left) / 2;
            if (stock[middle] > stock[right])
                left = middle + 1;
            else if (stock[middle] < stock[right])
                right = middle;
            else
                --right;
        }
        return stock[left];
    }
};
