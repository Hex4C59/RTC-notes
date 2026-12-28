#include "../submit/127.hpp"
#include "../common/check.hpp"
#include <set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Words = std::vector<std::string>;
    auto check = [&](std::string begin, std::string end, Words words, int expected) {
        auto label = show(begin) + " to " + show(end) + " via " + show(words);
        t.eq(Solution().ladderLength(begin, end, words), expected, label);
    };
    check("cat", "dog", {"cot", "cog", "dog", "dot"}, 4);
    check("cat", "cot", {"cat", "cot"}, 2);
    check("cat", "cog", {"cot"}, 0);
    check("aa", "zz", {"zz"}, 0);
    check("a", "z", {"z"}, 2);
    Words many;
    for (int i = 0; i < 5000; ++i) {
        int value = i;
        std::string s(10, 'a');
        for (char& ch : s) {
            ch = static_cast<char>('a' + value % 26);
            value /= 26;
        }
        many.push_back(s);
    }
    check("aaaaaaaaaa", many.back(), many, 4);
    for (int trial = 0; trial < 210; ++trial) {
        std::string first = t.word(3, "abcd"), last;
        do {
            last = t.word(3, "abcd");
        } while (last == first);
        std::set<std::string> unique;
        if (trial % 2 == 0) unique.insert(last);
        int count = t.number(1, 25);
        while (static_cast<int>(unique.size()) < count)
            unique.insert(t.word(3, "abcd"));
        Words words(unique.begin(), unique.end()), all = words;
        all.push_back(first);
        int n = static_cast<int>(all.size());
        std::vector<int> lengths(n, 1000);
        lengths.back() = 1;
        for (int pass = 0; pass < n; ++pass) {
            bool changed = false;
            for (int i = 0; i < n; ++i)
                for (int j = 0; j < n - 1; ++j) {
                    int diff = 0;
                    for (int k = 0; k < 3; ++k)
                        if (all[i][k] != all[j][k]) ++diff;
                    if (diff == 1 && lengths[i] + 1 < lengths[j]) {
                        lengths[j] = lengths[i] + 1;
                        changed = true;
                    }
                }
            if (!changed) break;
        }
        int best = 1000;
        for (int i = 0; i < n - 1; ++i)
            if (all[i] == last) best = lengths[i];
        check(first, last, words, best == 1000 ? 0 : best);
    }
    return t.finish();
}
