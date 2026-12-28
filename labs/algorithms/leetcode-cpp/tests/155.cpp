#include "../submit/155.hpp"
#include "../common/check.hpp"
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    MinStack a;
    a.push(5);
    a.push(2);
    a.push(2);
    t.eq(a.getMin(), 2, "5 2 2");
    a.pop();
    t.eq(a.getMin(), 2, "5 2");
    a.pop();
    t.eq(a.top(), 5, "5");
    a.push(INT_MAX);
    a.push(INT_MIN);
    t.eq(a.getMin(), INT_MIN, "min int");
    a.pop();
    t.eq(a.getMin(), 5, "restored");
    for (int trial = 0; trial < 100; ++trial) {
        MinStack stack;
        std::vector<int> model;
        std::string history;
        for (int i = 0; i < 100; ++i) {
            if (model.empty() || t.number(0, 2)) {
                int value = t.number(-10, 10);
                model.push_back(value);
                stack.push(value);
                history += " +(" + show(value) + ")";
            } else {
                model.pop_back();
                stack.pop();
                history += " pop";
            }
            if (!model.empty()) {
                t.eq(stack.top(), model.back(), history);
                t.eq(stack.getMin(), *std::min_element(model.begin(), model.end()),
                     history);
            }
        }
    }
    MinStack many;
    for (int i = 14999; i >= 0; --i)
        many.push(i);
    for (int i = 0; i < 7500; ++i) {
        t.eq(many.getMin(), i, "pop sequence " + show(i));
        many.pop();
    }
    return t.finish();
}
