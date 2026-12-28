#include "../submit/97.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string a, std::string b, std::string goal, bool expected) {
        t.eq(Solution().isInterleave(a, b, goal), expected,
             show(a) + " + " + show(b) + " -> " + show(goal));
    };
    check("ab", "ac", "acab", true);
    check("", "", "", true);
    check("", "a", "a", true);
    check("ab", "", "ba", false);
    check("ab", "c", "ac", false);
    check("ab", "cd", "adbc", false);
    check("a", "b", "ba", true);
    check("ab", "ac", "acba", false);
    check("aa", "bb", "abab", true);
    check(std::string(100, 'a'), std::string(100, 'a'), std::string(199, 'a') + "b", false);
    check(std::string(100, 'a'), std::string(100, 'a'), std::string(200, 'a'), true);
    for (int trial = 0; trial < 420; ++trial) {
        auto a = t.word(t.number(0, 6), "ab");
        auto b = t.word(t.number(0, 6), "ab");
        std::string order(a.size(), '1');
        order += std::string(b.size(), '2');
        auto goal = t.word(static_cast<int>(order.size()), "ab");
        if (trial % 3 == 0) goal = a + b;
        bool expected = false;
        do {
            std::size_t i = 0, j = 0;
            std::string merged;
            for (char source : order) {
                if (source == '1')
                    merged.push_back(a[i++]);
                else
                    merged.push_back(b[j++]);
            }
            if (merged == goal) {
                expected = true;
                break;
            }
        } while (std::next_permutation(order.begin(), order.end()));
        check(a, b, goal, expected);
    }
    return t.finish();
}
