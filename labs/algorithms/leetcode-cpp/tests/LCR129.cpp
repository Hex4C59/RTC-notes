#include "../submit/LCR129.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <cstdlib>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    using Rows = std::vector<std::string>;
    auto check = [&](Rows rows, std::string word, bool expected) {
        std::vector<std::vector<char>> grid;
        for (auto& row : rows)
            grid.emplace_back(row.begin(), row.end());
        auto original = grid;
        auto label = show(rows) + " " + word;
        t.eq(Solution().wordPuzzle(grid, word), expected, label);
        t.eq(grid, original, "restore " + label);
    };
    check({"ABC", "BXY"}, "ABC", true);
    check({"ABXA"}, "ABA", false);
    check({"ABA"}, "BA", true);
    check(Rows(6, "AAAAAA"), std::string(14, 'A') + "Z", false);
    check({"ABX"}, "ABA", false);
    check({"AB"}, "ABA", false);
    check({"AB", "CD"}, "AD", false);
    check({"A"}, "A", true);
    check({"A"}, "a", false);
    check({"ABC", "XBA"}, "ABBA", true);
    check({"ABC", "ABD"}, "ABC", true);
    check(Rows(6, "AAAAAA"), std::string(15, 'A'), true);
    for (int trial = 0; trial < 250; ++trial) {
        int height = t.number(1, 4), width = t.number(1, 4);
        Rows rows;
        for (int i = 0; i < height; ++i)
            rows.push_back(t.word(width, "AbC"));
        auto word = t.word(t.number(1, 7), "AbC");
        std::vector<std::vector<int>> paths;
        for (int pos = 0; pos < height * width; ++pos)
            if (rows[pos / width][pos % width] == word[0]) paths.push_back({pos});
        for (std::size_t index = 1; index < word.size(); ++index) {
            std::vector<std::vector<int>> next;
            for (auto& path : paths) {
                auto last = path.back();
                for (int p = 0; p < width * height; ++p) {
                    if (rows[p / width][p % width] != word[index]) continue;
                    if (std::find(path.begin(), path.end(), p) != path.end()) continue;
                    if (std::abs(p / width - last / width) +
                            std::abs(p % width - last % width) !=
                        1)
                        continue;
                    auto copy = path;
                    copy.push_back(p);
                    next.push_back(copy);
                }
            }
            paths = next;
        }
        check(rows, word, !paths.empty());
    }
    return t.finish();
}
