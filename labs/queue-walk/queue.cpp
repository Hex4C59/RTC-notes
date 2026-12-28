// A teaching clock. No sleeping, network or real video.
#include <deque>
#include <iostream>
#include <string>

int main(int argc, char** argv) {
    const std::string mode = argc == 2 ? argv[1] : "keep";
    if (argc > 2 || (mode != "keep" && mode != "cap" && mode != "expire" &&
                     mode != "refresh" && mode != "fast" && mode != "catch")) {
        std::cerr << "usage: queue [keep|cap|expire|refresh|fast|catch]\n";
        return 2;
    }
    std::deque<int> pending;
    int made = 0, sent = 0, dropped = 0, resumed = 0, last = 0;
    bool waiting = false;
    std::cout << "sec,in,out,drop,left,oldest_ms,last_id,resumes\n";
    for (int ms = 1; ms <= 4000; ++ms) {
        if (ms % 40 == 0) {
            ++made;
            const bool key = (made - 1) % 25 == 0;
            if (mode == "refresh" && pending.size() == 10) {
                dropped += static_cast<int>(pending.size());
                pending.clear();
                waiting = true;
            }
            if (waiting && key) {
                waiting = false;
                ++resumed;
            }
            if (waiting) {
                ++dropped;
            } else {
                if (mode == "cap" && pending.size() == 10) {
                    pending.pop_front();
                    ++dropped;
                }
                pending.push_back(made);
            }
        }
        if (mode == "expire") {
            while (!pending.empty() && ms - pending.front() * 40 > 200) {
                pending.pop_front();
                ++dropped;
            }
        }
        int interval = mode == "fast" ? 40 : 50;
        if (mode == "catch" && ms > 2000) interval = 25;
        if (ms % interval == 0 && !pending.empty()) {
            last = pending.front();
            pending.pop_front();
            ++sent;
        }
        if (ms % 1000 == 0) {
            const int age = pending.empty() ? -1 : ms - pending.front() * 40;
            std::cout << ms / 1000 << ',' << made << ',' << sent << ',' << dropped
                      << ',' << pending.size() << ',' << age << ',' << last
                      << ',' << resumed << '\n';
        }
    }
}
