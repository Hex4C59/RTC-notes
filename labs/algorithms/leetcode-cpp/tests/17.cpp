#include "../submit/17.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](std::string digits) {
        std::vector<std::string> expected{""};
        const std::string owner = "22233344455566677778889999";
        for (char target : digits) {
            std::vector<std::string> next;
            for (auto& text : expected) {
                for (int i = 0; i < 26; ++i)
                    if (owner[i] == target)
                        next.push_back(text + static_cast<char>('a' + i));
            }
            expected = next;
        }
        auto actual = solver.letterCombinations(digits);
        std::sort(actual.begin(), actual.end());
        t.eq(actual, expected, digits);
    };
    check("24");
    check("2");
    check("7");
    check("9");
    check("7779");
    check("22");
    for (int trial = 0; trial < 270; ++trial)
        check(t.word(t.number(1, 4), "23456789"));
    return t.finish();
}
