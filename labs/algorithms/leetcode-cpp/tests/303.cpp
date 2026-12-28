#include "../submit/303.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    std::vector<int> a{4, -2, 7, 1};
    NumArray first(a);
    t.eq(first.sumRange(1, 3), 6, "last three");
    t.eq(first.sumRange(0, 0), 4, "first only");
    t.eq(first.sumRange(2, 2), 7, "single");
    t.eq(first.sumRange(0, 3), 10, "all");
    std::vector<int> high(10000, 100000), low(10000, -100000);
    NumArray positives(high), negatives(low);
    for (int i = 0; i < 10000; ++i) {
        t.eq(positives.sumRange(i, 9999), (10000 - i) * 100000, "positive tail");
        t.eq(negatives.sumRange(0, i), -(i + 1) * 100000, "negative prefix");
    }
    t.eq(first.sumRange(1, 3), 6, "independent instances");
    for (int trial = 0; trial < 150; ++trial) {
        auto nums = t.numbers(t.number(1, 22), -100, 100);
        NumArray table(nums);
        for (int left = 0; left < static_cast<int>(nums.size()); ++left) {
            for (int right = left; right < static_cast<int>(nums.size()); ++right) {
                int result = 0;
                for (int i = left; i <= right; ++i)
                    result += nums[i];
                t.eq(table.sumRange(left, right), result,
                     show(nums) + " [" + show(left) + "," + show(right) + "]");
            }
        }
    }
    return t.finish();
}
