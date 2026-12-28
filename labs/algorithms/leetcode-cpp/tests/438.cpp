#include "../submit/438.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string text, std::string target) {
        auto key = target;
        std::sort(key.begin(), key.end());
        std::vector<int> expected;
        for (std::size_t i = 0; i + key.size() <= text.size(); ++i) {
            auto part = text.substr(i, key.size());
            std::sort(part.begin(), part.end());
            if (part == key) expected.push_back(static_cast<int>(i));
        }
        auto actual = Solution().findAnagrams(text, target);
        std::sort(actual.begin(), actual.end());
        t.eq(actual, expected, show(text) + " " + show(target));
    };
    check("abbab", "ab");
    check("a", "a");
    check("ab", "abc");
    check("aaaa", "aa");
    check("aabc", "aab");
    check(std::string(30000, 'z'), std::string(30000, 'z'));
    for (int trial = 0; trial < 480; ++trial) {
        auto a = t.word(t.number(1, 38), "abc");
        auto b = t.word(t.number(1, 9), "abc");
        check(a, b);
    }
    return t.finish();
}
