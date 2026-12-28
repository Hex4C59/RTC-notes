#include "../submit/232.hpp"
#include "../common/check.hpp"
#include <deque>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    MyQueue line;
    t.require(line.empty(), "start");
    line.push(4);
    line.push(7);
    t.eq(line.peek(), 4, "first look");
    t.eq(line.peek(), 4, "second look");
    line.push(9);
    t.eq(line.pop(), 4, "old first");
    t.eq(line.pop(), 7, "old second");
    t.require(!line.empty(), "item only in incoming");
    t.eq(line.pop(), 9, "newest");
    t.require(line.empty(), "end");
    MyQueue full;
    for (int i = 0; i < 50; ++i)
        full.push(1 + i % 9);
    for (int i = 0; i < 50; ++i)
        t.eq(full.pop(), 1 + i % 9, "bulk " + show(i));
    for (int trial = 0; trial < 140; ++trial) {
        MyQueue q;
        std::deque<int> expected;
        std::string history;
        for (int step = 0; step < 100; ++step) {
            int op = t.number(0, 3);
            if (op == 0 || (expected.empty() && op != 3)) {
                int x = t.number(1, 9);
                q.push(x);
                expected.push_back(x);
                history += " push " + show(x);
            } else if (op == 1) {
                history += " pop";
                t.eq(q.pop(), expected.front(), history);
                expected.pop_front();
            } else if (op == 2) {
                history += " peek";
                t.eq(q.peek(), expected.front(), history);
            } else {
                history += " empty";
                t.eq(q.empty(), expected.empty(), history);
            }
        }
    }
    return t.finish();
}
