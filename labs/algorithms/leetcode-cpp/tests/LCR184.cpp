#include "../submit/LCR184.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <deque>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Checkout example;
    t.eq(example.remove(), -1, "empty");
    t.eq(example.get_max(), -1, "empty");
    example.add(4);
    example.add(8);
    example.add(8);
    example.add(3);
    t.eq(example.get_max(), 8, "4 8 8 3");
    t.eq(example.remove(), 4, "4 out");
    t.eq(example.remove(), 8, "first 8 out");
    t.eq(example.get_max(), 8, "8 3");
    t.eq(example.remove(), 8, "last 8 out");
    t.eq(example.get_max(), 3, "3");
    t.eq(example.remove(), 3, "3 out");
    t.eq(example.get_max(), -1, "drained");
    for (int round = 0; round < 100; ++round) {
        Checkout desk;
        std::deque<int> all;
        for (int step = 0; step < 200; ++step) {
            int action = t.number(0, 3);
            auto label = show(round) + " " + show(step) + " size " + show(all.size());
            if (action <= 1) {
                int value = t.number(1, 15);
                desk.add(value);
                all.push_back(value);
            } else if (action == 2) {
                t.eq(desk.remove(), all.empty() ? -1 : all.front(), label);
                if (!all.empty()) all.pop_front();
            } else {
                t.eq(desk.get_max(),
                     all.empty() ? -1 : *std::max_element(all.begin(), all.end()), label);
            }
        }
    }
    Checkout stress;
    for (int i = 9998; i > 0; --i)
        stress.add(i);
    stress.add(100000);
    t.eq(stress.get_max(), 100000, "evict many");
    return t.finish();
}
