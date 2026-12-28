#include "../submit/622.hpp"
#include "../common/check.hpp"
#include <deque>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    MyCircularQueue q(3);
    t.require(q.isEmpty(), "new");
    t.require(!q.deQueue(), "empty pop");
    t.eq(q.Front(), -1, "empty front");
    t.eq(q.Rear(), -1, "empty rear");
    for (int x : {7, 8, 9})
        t.require(q.enQueue(x), "push " + show(x));
    t.require(!q.enQueue(4), "reject");
    t.eq(q.Front(), 7, "unchanged");
    t.eq(q.Rear(), 9, "tail unchanged");
    t.require(q.deQueue() && q.enQueue(4), "wrap");
    t.eq(q.Front(), 8, "new front");
    t.eq(q.Rear(), 4, "new tail");
    t.require(q.isFull(), "full");
    MyCircularQueue single(1);
    t.require(single.enQueue(0) && !single.enQueue(1), "one slot");
    t.eq(single.Rear(), 0, "zero is valid");
    t.require(single.deQueue() && single.enQueue(1000), "one slot reuse");
    t.eq(single.Front(), 1000, "largest");
    MyCircularQueue large(1000);
    for (int i = 0; i < 1000; ++i)
        t.require(large.enQueue(i), "fill");
    for (int i = 0; i < 1000; ++i) {
        t.eq(large.Front(), i, "in order");
        t.require(large.deQueue(), "remove");
    }
    for (int trial = 0; trial < 65; ++trial) {
        int cap = t.number(1, 16);
        MyCircularQueue ring(cap);
        std::deque<int> reference;
        std::string input = "cap " + show(cap);
        for (int i = 0; i < 1000; ++i) {
            int op = t.number(0, 7);
            if (op < 2) {
                int value = t.number(0, 1000);
                input += " +" + show(value);
                bool allowed = static_cast<int>(reference.size()) < cap;
                t.eq(ring.enQueue(value), allowed, input);
                if (allowed) reference.push_back(value);
            } else if (op < 4) {
                input += " -";
                t.eq(ring.deQueue(), !reference.empty(), input);
                if (!reference.empty()) reference.pop_front();
            } else if (op == 4)
                t.eq(ring.Front(), reference.empty() ? -1 : reference.front(),
                     input + " front");
            else if (op == 5)
                t.eq(ring.Rear(), reference.empty() ? -1 : reference.back(),
                     input + " rear");
            else if (op == 6)
                t.eq(ring.isFull(), static_cast<int>(reference.size()) == cap,
                     input + " full");
            else
                t.eq(ring.isEmpty(), reference.empty(), input + " empty");
        }
    }
    return t.finish();
}
