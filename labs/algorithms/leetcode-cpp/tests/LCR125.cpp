#include "../submit/LCR125.hpp"
#include "../common/check.hpp"
#include <queue>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    CQueue books;
    t.eq(books.deleteHead(), -1, "empty");
    books.appendTail(4);
    books.appendTail(8);
    t.eq(books.deleteHead(), 4, "4,8");
    books.appendTail(6);
    t.eq(books.deleteHead(), 8, "8,6");
    t.eq(books.deleteHead(), 6, "6");
    t.eq(books.deleteHead(), -1, "drained");
    CQueue stress;
    for (int id = 1; id <= 5000; ++id)
        stress.appendTail(id);
    for (int id = 1; id <= 5000; ++id)
        t.eq(stress.deleteHead(), id, "batch " + show(id));
    for (int round = 0; round < 70; ++round) {
        CQueue queue;
        std::queue<int> baseline;
        for (int step = 0; step < 260; ++step) {
            if (t.number(0, 1)) {
                int value = t.number(1, 10000);
                queue.appendTail(value);
                baseline.push(value);
            } else {
                int expected = baseline.empty() ? -1 : baseline.front();
                if (!baseline.empty()) baseline.pop();
                t.eq(queue.deleteHead(), expected,
                     "round " + show(round) + " step " + show(step));
            }
        }
    }
    return t.finish();
}
