#include <vector>

class Solution {

    void exchange(int& a, int& b) {
        int saved = a;
        a = b;
        b = saved;
    }
    void siftDown(std::vector<int>& values, int root, int size) {
        while (2 * root + 1 < size) {
            int child = 2 * root + 1;
            if (child + 1 < size && values[child + 1] > values[child]) {
                ++child;
            }
            if (values[root] >= values[child]) break;
            exchange(values[root], values[child]);
            root = child;
        }
    }

public:
    std::vector<int> sortArray(std::vector<int>& nums) {

        int n = static_cast<int>(nums.size());
        for (int root = n / 2 - 1; root >= 0; --root) {
            siftDown(nums, root, n);
        }
        for (int end = n - 1; end > 0; --end) {
            exchange(nums[0], nums[end]);
            siftDown(nums, 0, end);
        }
        return nums;
    }
};
