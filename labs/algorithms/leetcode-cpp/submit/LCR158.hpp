#include <vector>
#include <unordered_map>

class Solution {
public:
    int inventoryManagement(std::vector<int>& stock) {
        std::unordered_map<int, int> count;
        int half = static_cast<int>(stock.size()) / 2;
        for (int id : stock) {
            ++count[id];
            if (count[id] > half) return id;
        }
        return 0;
    }
};
