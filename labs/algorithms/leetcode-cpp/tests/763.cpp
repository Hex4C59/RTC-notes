#include "../submit/763.hpp"
#include "../common/check.hpp"
#include <array>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string s) {
        std::vector<int> best;
        int n = static_cast<int>(s.size());
        for (int cuts = 0; cuts < (1 << (n - 1)); ++cuts) {
            std::array<int, 26> assigned{};
            int group = 1, length = 0;
            std::vector<int> parts;
            bool ok = true;
            for (int i = 0; i < n; ++i) {
                int id = s[i] - 'a';
                if (assigned[id] && assigned[id] != group) {
                    ok = false;
                    break;
                }
                assigned[id] = group;
                ++length;
                if (i == n - 1 || (cuts & (1 << i))) {
                    parts.push_back(length);
                    length = 0;
                    ++group;
                }
            }
            if (ok && parts.size() > best.size()) best = parts;
        }
        t.eq(Solution().partitionLabels(s), best, s);
    };
    check("abaccbdefd");
    check("a");
    check("abc");
    check("abba");
    check("abacb");
    check("aaaa");
    t.eq(Solution().partitionLabels(std::string(500, 'x')), std::vector<int>{500}, "same");
    for (int trial = 0; trial < 250; ++trial)
        check(t.word(t.number(1, 11), "abcde"));
    return t.finish();
}
