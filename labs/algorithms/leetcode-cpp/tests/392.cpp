#include "../submit/392.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string pattern, std::string text, bool expected) {
        t.eq(Solution().isSubsequence(pattern, text), expected,
             show(pattern) + " " + show(text));
    };
    check("ace", "abcde", true);
    check("", "", true);
    check("a", "", false);
    check("aa", "a", false);
    check("ca", "abc", false);
    check(std::string(100, 'a'), std::string(10000, 'a'), true);
    for (int i = 0; i < 260; ++i) {
        auto pattern = t.word(t.number(0, 7), "abc");
        auto text = t.word(t.number(0, 11), "abc");
        bool possible = false;
        for (unsigned mask = 0; mask < (1u << text.size()); ++mask) {
            std::string choice;
            for (std::size_t j = 0; j < text.size(); ++j)
                if (mask & (1u << j)) choice.push_back(text[j]);
            if (choice == pattern) {
                possible = true;
                break;
            }
        }
        check(pattern, text, possible);
    }
    return t.finish();
}
