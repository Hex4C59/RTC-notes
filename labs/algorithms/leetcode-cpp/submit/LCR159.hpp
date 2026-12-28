#include <utility>
#include <vector>

class Solution {
public:
    std::vector<int> inventoryManagement(std::vector<int>& stock, int cnt) {
        if (cnt == 0) return {};
        int first = 0;
        int last = static_cast<int>(stock.size());
        while (first < last) {
            int pivot = stock[first + (last - first) / 2];
            int smaller = first;
            int scan = first;
            int greater = last;
            while (scan < greater) {
                if (stock[scan] < pivot) {
                    std::swap(stock[scan], stock[smaller]);
                    ++scan;
                    ++smaller;
                } else if (stock[scan] > pivot) {
                    --greater;
                    std::swap(stock[scan], stock[greater]);
                } else {
                    ++scan;
                }
            }
            if (cnt < smaller)
                last = smaller;
            else if (cnt > greater)
                first = greater;
            else
                break;
        }
        return std::vector<int>(stock.begin(), stock.begin() + cnt);
    }
};
