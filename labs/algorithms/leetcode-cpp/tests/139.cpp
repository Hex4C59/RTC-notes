#include "../submit/139.hpp"
#include "../common/check.hpp"
#include <set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Words = std::vector<std::string>;
    auto check = [&](std::string s, Words words, bool expected) {
        auto label = s + " via " + show(words);
        t.eq(Solution().wordBreak(s, words), expected, label);
    };
    check("abc", {"a", "ab", "bc"}, true);
    check("a", {"a"}, true);
    check("a", {"b"}, false);
    check("xyz", {"yz"}, false);
    check("abab", {"ab"}, true);
    check(std::string(299, 'a') + "b", {"a", "aa", "aaa", "aaaa", "aaaaa"}, false);
    Words many;
    for (int i = 0; i < 1000; ++i) {
        int value = i;
        std::string w(20, 'z');
        for (int j = 0; j < 3; ++j) {
            w[j] = static_cast<char>('a' + value % 26);
            value /= 26;
        }
        many.push_back(w);
    }
    check(std::string(300, 'a'), many, false);
    for (int trial = 0; trial < 245; ++trial) {
        int n = t.number(1, 10);
        auto s = t.word(n, "abc");
        std::set<std::string> dict;
        int count = t.number(1, 14);
        while (static_cast<int>(dict.size()) < count)
            dict.insert(t.word(t.number(1, 4), "abc"));
        bool expected = false;
        for (int mask = 0; mask < (1 << (n - 1)); ++mask) {
            int begin = 0;
            bool ok = true;
            for (int end = 0; end < n; ++end) {
                if (end != n - 1 && !(mask & (1 << end))) continue;
                if (!dict.count(s.substr(begin, end - begin + 1))) {
                    ok = false;
                    break;
                }
                begin = end + 1;
            }
            if (ok) {
                expected = true;
                break;
            }
        }
        check(s, Words(dict.begin(), dict.end()), expected);
    }
    return t.finish();
}
