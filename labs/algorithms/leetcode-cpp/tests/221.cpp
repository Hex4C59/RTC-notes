#include "../submit/221.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <string>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::vector<std::string>& text, int expected) {
        std::vector<std::vector<char>> matrix;
        for (const auto& row : text)
            matrix.emplace_back(row.begin(), row.end());
        t.eq(Solution().maximalSquare(matrix), expected, show(text));
    };
    check({"011", "111", "011"}, 4);
    check({"0"}, 0);
    check({"1"}, 1);
    check({"01", "11"}, 1);
    check({"110", "110", "000"}, 4);
    check({"111", "111", "111"}, 9);
    check({"11", "00", "11"}, 1);
    check(std::vector<std::string>(300, std::string(300, '1')), 90000);
    for (int trial = 0; trial < 400; ++trial) {
        int rows = t.number(1, 8), cols = t.number(1, 8);
        std::vector<std::string> text(rows);
        for (auto& row : text)
            row = t.word(cols, "011");
        int area = 0;
        for (int r = 0; r < rows; ++r)
            for (int c = 0; c < cols; ++c) {
                for (int len = 1; r + len <= rows && c + len <= cols; ++len) {
                    bool ok = true;
                    for (int i = r; i < r + len; ++i)
                        for (int j = c; j < c + len; ++j)
                            if (text[i][j] != '1') ok = false;
                    if (ok) area = std::max(area, len * len);
                }
            }
        check(text, area);
    }
    return t.finish();
}
