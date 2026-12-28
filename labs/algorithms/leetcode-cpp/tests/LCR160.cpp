#include "../submit/LCR160.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> input) {
        MedianFinder stream;
        std::vector<int> all;
        for (int value : input) {
            stream.addNum(value);
            all.push_back(value);
            auto sorted = all;
            std::sort(sorted.begin(), sorted.end());
            long long sum = static_cast<long long>(sorted[(sorted.size() - 1) / 2]) +
                            sorted[sorted.size() / 2];
            auto label = show(all);
            t.eq(stream.findMedian(), sum / 2.0, label);
            t.eq(stream.findMedian(), sum / 2.0, label + " twice");
        }
    };
    check({7, 1, 5, 9, 8});
    check({INT_MAX, INT_MAX, INT_MIN, INT_MIN});
    check({INT_MIN, INT_MIN});
    check({2, 3});
    check({-8, -8, -1});
    for (int trial = 0; trial < 290; ++trial)
        check(t.numbers(t.number(1, 50), -90, 90));
    MedianFinder stream;
    for (int i = 0; i < 25000; ++i) {
        stream.addNum(-i);
        t.eq(stream.findMedian(), -i / 2.0, show(i));
    }
    return t.finish();
}
