// Starter: finish the two actions. "keep" only.
#include <deque>
#include <iostream>
int main() {
    std::deque<int> pending;
    int made = 0, sent = 0, last = 0;
    std::cout << "sec,in,out,drop,left,oldest_ms,last_id,resumes\n";
    for (int ms = 1; ms <= 4000; ++ms) {
        if (ms % 40 == 0) {
            ++made;
            // TODO 1: append the new frame number.
        }
        if (ms % 50 == 0 && !pending.empty()) {
            // TODO 2: save the oldest frame number, remove it and count it.
        }
        if (ms % 1000 == 0) {
            const int age = pending.empty() ? -1 : ms - pending.front() * 40;
            std::cout << ms / 1000 << ',' << made << ',' << sent << ",0,"
                      << pending.size() << ',' << age << ',' << last << ",0\n";
        }
    }
}
