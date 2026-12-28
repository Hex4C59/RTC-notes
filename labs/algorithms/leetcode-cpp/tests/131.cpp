#include "../submit/131.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](std::string s) {
        int n = static_cast<int>(s.size());
        std::vector<std::vector<std::string>> expected;
        for (int mask = 0; mask < (1 << (n - 1)); ++mask) {
            std::vector<std::string> pieces;
            int start = 0;
            bool valid = true;
            for (int end = 0; end < n; ++end) {
                if (end != n - 1 && !(mask & (1 << end))) continue;
                auto piece = s.substr(start, end - start + 1);
                if (piece != std::string(piece.rbegin(), piece.rend())) {
                    valid = false;
                    break;
                }
                pieces.push_back(piece);
                start = end + 1;
            }
            if (valid) expected.push_back(pieces);
        }
        auto actual = solver.partition(s);
        std::sort(actual.begin(), actual.end());
        std::sort(expected.begin(), expected.end());
        t.eq(actual, expected, s);
    };
    check("abb");
    check("a");
    check("aba");
    check("abba");
    check("abc");
    check(std::string(16, 'x'));
    for (int trial = 0; trial < 160; ++trial)
        check(t.word(t.number(1, 11), "abc"));
    return t.finish();
}
