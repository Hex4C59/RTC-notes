#include "../submit/433.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Words = std::vector<std::string>;
    auto check = [&](std::string start, std::string end, Words bank, int expected) {
        auto label = show(start) + " to " + show(end) + " via " + show(bank);
        t.eq(Solution().minMutation(start, end, bank), expected, label);
    };
    check("AAAAAAAA", "CCAAAAAA", {"CAAAAAAA", "CCAAAAAA", "AAAAAAAT"}, 2);
    check("AAAAAAAA", "CCAAAAAA", {"CCAAAAAA"}, -1);
    check("AAAAAAAA", "AAAAAAAA", {}, 0);
    check("AAAAAAAA", "GAAAAAAA", {}, -1);
    check("AAAAAAAA", "GAAAAAAA", {"AAAAAAAA", "GAAAAAAA", "GAAAAAAA"}, 1);
    for (int trial = 0; trial < 270; ++trial) {
        auto key = [&]() { return t.word(4, "AC") + "TTTT"; };
        std::string start = key(), end = key();
        int count = t.number(0, 10);
        Words bank;
        for (int i = 0; i < count; ++i)
            bank.push_back(key());
        Words words = bank;
        words.push_back(start);
        int n = count + 1;
        std::vector<std::vector<int>> d(n, std::vector<int>(n, 100));
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < n; ++j) {
                if (words[i] == words[j]) d[i][j] = 0;
                for (int k = 0; k < 8; ++k) {
                    auto changed = words[i];
                    changed[k] = words[j][k];
                    if (changed == words[j]) d[i][j] = std::min(1, d[i][j]);
                }
            }
        for (int k = 0; k < n; ++k)
            for (int i = 0; i < n; ++i)
                for (int j = 0; j < n; ++j)
                    d[i][j] = std::min(d[i][j], d[i][k] + d[k][j]);
        int best = 100;
        for (int i = 0; i < n; ++i)
            if (words[i] == end) best = std::min(best, d[count][i]);
        check(start, end, bank, best == 100 ? -1 : best);
    }
    return t.finish();
}
