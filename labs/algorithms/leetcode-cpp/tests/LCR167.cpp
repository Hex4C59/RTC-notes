#include "../submit/LCR167.hpp"
#include "../common/check.hpp"
#include <set>
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::string& actions, int expected) {
        t.eq(Solution().dismantlingAction(actions), expected, show(actions));
    };
    check("", 0);
    check(" ", 1);
    check("kmmKk", 3);
    check("abba", 2);
    check("AAa", 2);
    check("a 0a!", 4);
    check(std::string(40000, 'x'), 1);
    for (int trial = 0; trial < 580; ++trial) {
        auto actions = t.word(t.number(0, 25), "aAbB-9 *");
        int best = 0;
        for (int first = 0; first < static_cast<int>(actions.size()); ++first) {
            std::set<char> seen;
            for (int last = first; last < static_cast<int>(actions.size()); ++last) {
                if (!seen.insert(actions[last]).second) break;
                best = std::max(best, last - first + 1);
            }
        }
        check(actions, best);
    }
    return t.finish();
}
