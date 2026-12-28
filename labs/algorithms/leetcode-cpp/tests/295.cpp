#include "../submit/295.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a) {
        MedianFinder stream;
        std::vector<int> sorted;
        for (int x : a) {
            stream.addNum(x);
            sorted.insert(std::lower_bound(sorted.begin(), sorted.end(), x), x);
            double expected =
                (sorted[(sorted.size() - 1) / 2] + sorted[sorted.size() / 2]) / 2.0;
            auto label = show(a) + " received=" + show(sorted.size());
            t.eq(stream.findMedian(), expected, label);
            t.eq(stream.findMedian(), expected, label);
        }
    };
    check({5, 2, 8, 3});
    check({-100000, 100000});
    check({4, 4, 4});
    check({-1, -2, -3, -4});
    for (int i = 0; i < 200; ++i)
        check(t.numbers(t.number(1, 60), -100, 100));
    MedianFinder many;
    for (int value = 0; value < 25000; ++value) {
        many.addNum(value);
        t.eq(many.findMedian(), value / 2.0, "monotone " + show(value));
    }

    return t.finish();
}
