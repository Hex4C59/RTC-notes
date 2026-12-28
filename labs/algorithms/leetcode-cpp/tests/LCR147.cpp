#include "../submit/LCR147.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    MinStack stack;
    stack.push(5);
    stack.push(2);
    stack.push(2);
    stack.push(7);
    t.eq(stack.getMin(), 2, "5 2 2 7");
    stack.pop();
    stack.pop();
    t.eq(stack.getMin(), 2, "second minimum remains");
    stack.pop();
    t.eq(stack.top(), 5, "top 5");
    t.eq(stack.getMin(), 5, "5");
    stack.push(INT_MAX);
    stack.push(INT_MIN);
    t.eq(stack.getMin(), INT_MIN, "min int");
    stack.pop();
    t.eq(stack.top(), INT_MAX, "max int");
    for (int round = 0; round < 70; ++round) {
        MinStack current;
        std::vector<int> baseline;
        for (int step = 0; step < 200; ++step) {
            if (baseline.empty() || t.number(0, 4) < 3) {
                int x = t.number(-8, 8);
                current.push(x);
                baseline.push_back(x);
            } else {
                current.pop();
                baseline.pop_back();
            }
            if (!baseline.empty()) {
                auto label = show(baseline);
                t.eq(current.top(), baseline.back(), label);
                t.eq(current.getMin(), *std::min_element(baseline.begin(), baseline.end()),
                     label);
            }
        }
    }
    MinStack stress;
    for (int i = 10000; i > 0; --i)
        stress.push(i);
    for (int i = 1; i <= 10000; ++i) {
        t.eq(stress.getMin(), i, show(i));
        stress.pop();
    }
    return t.finish();
}
