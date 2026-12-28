#include "../submit/22.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    for (int n = 1; n <= 8; ++n) {
        std::vector<std::string> expected;
        for (int bits = 0; bits < (1 << (2 * n)); ++bits) {
            std::string text;
            for (int i = 0; i < 2 * n; ++i)
                text.push_back((bits & (1 << i)) ? '(' : ')');
            auto rest = text;
            for (;;) {
                auto matched = rest.find("()");
                if (matched == std::string::npos) break;
                rest.erase(matched, 2);
            }
            if (rest.empty()) expected.push_back(text);
        }
        auto actual = solver.generateParenthesis(n);
        std::sort(expected.begin(), expected.end());
        std::sort(actual.begin(), actual.end());
        t.eq(actual, expected, show(n));
    }
    return t.finish();
}
