#include "../submit/242.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::string& first, const std::string& second, bool expected) {
        t.eq(Solution().isAnagram(first, second), expected,
             show(first) + " vs " + show(second));
    };
    check("aab", "aba", true);
    check("a", "a", true);
    check("a", "b", false);
    check("aab", "abb", false);
    check("ab", "a", false);
    check("z", "z", true);
    check(std::string(50000, 'z'), std::string(50000, 'z'), true);
    for (int trial = 0; trial < 400; ++trial) {
        auto first = t.word(t.number(1, 18), "abz");
        auto second = t.word(static_cast<int>(first.size()), "abz");
        auto a = first, b = second;
        std::sort(a.begin(), a.end());
        std::sort(b.begin(), b.end());
        check(first, second, a == b);
    }
    return t.finish();
}
