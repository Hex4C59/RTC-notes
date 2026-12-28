#include "../submit/212.hpp"
#include "../common/check.hpp"
#include <set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Words = std::vector<std::string>;
    Solution solver;
    auto check = [&](Words rows, Words words, Words expected) {
        std::vector<std::vector<char>> grid;
        for (auto& row : rows)
            grid.emplace_back(row.begin(), row.end());
        auto label = show(rows) + " words=" + show(words);
        const auto original = grid;
        auto actual = solver.findWords(grid, words);
        std::sort(actual.begin(), actual.end());
        std::sort(expected.begin(), expected.end());
        t.eq(actual, expected, label);
        t.eq(grid, original, "restore " + label);
    };
    check({"ab"}, {"a", "ab", "aba", "ba"}, {"a", "ab", "ba"});
    check({"a"}, {"a", "aa", "b"}, {"a"});
    check({"aa", "aa"}, {"aaa", "aaaa", "aaaaa"}, {"aaa", "aaaa"});
    check({"ax", "xb"}, {"ab"}, {});
    check(Words(12, std::string(12, 'a')), {"a", "aaaaaaaaaa", "ab"}, {"a", "aaaaaaaaaa"});
    Words large;
    for (int i = 0; i < 30000; ++i) {
        std::string word(10, 'z');
        int x = i;
        for (int j = 0; j < 4; ++j) {
            word[j] = static_cast<char>('a' + x % 26);
            x /= 26;
        }
        large.push_back(word);
    }
    check({"a"}, large, {});
    for (int trial = 0; trial < 140; ++trial) {
        int rows = t.number(1, 4), cols = t.number(1, 4);
        Words letters;
        for (int i = 0; i < rows; ++i)
            letters.push_back(t.word(cols, "abc"));
        std::set<std::string> dictionary;
        while (dictionary.size() < 14)
            dictionary.insert(t.word(t.number(1, 6), "abc"));
        Words words(dictionary.begin(), dictionary.end()), expected;
        struct Path {
            int row;
            int col;
            int visited;
            std::size_t length;
        };
        for (const auto& word : words) {
            std::vector<Path> todo;
            for (int pos = 0; pos < rows * cols; ++pos) {
                int r = pos / cols, c = pos % cols;
                if (letters[r][c] == word.front()) todo.push_back({r, c, 1 << pos, 1});
            }
            while (!todo.empty()) {
                auto p = todo.back();
                todo.pop_back();
                if (p.length == word.size()) {
                    expected.push_back(word);
                    break;
                }
                for (int pos = 0; pos < rows * cols; ++pos) {
                    int r = pos / cols, c = pos % cols;
                    if ((p.visited & (1 << pos)) ||
                        std::abs(r - p.row) + std::abs(c - p.col) != 1)
                        continue;
                    if (letters[r][c] == word[p.length])
                        todo.push_back({r, c, p.visited | (1 << pos), p.length + 1});
                }
            }
        }
        check(letters, words, expected);
    }
    return t.finish();
}
