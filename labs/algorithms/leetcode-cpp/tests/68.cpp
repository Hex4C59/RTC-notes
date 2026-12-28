#include "../submit/68.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<std::string> words, int width) {
        auto label = show(words) + " width=" + show(width);
        std::vector<std::string> expected;
        std::size_t index = 0;
        while (index < words.size()) {
            std::vector<std::string> cells{words[index++]};
            int used = static_cast<int>(cells[0].size());
            while (index < words.size() &&
                   used + 1 + static_cast<int>(words[index].size()) <= width) {
                used += 1 + static_cast<int>(words[index].size());
                cells.push_back(words[index++]);
            }
            std::vector<int> pad(cells.size(), 1);
            pad.back() = 0;
            if (index == words.size() || cells.size() == 1)
                pad.back() = width - used;
            else
                for (int j = 0; j < width - used; ++j)
                    ++pad[j % (cells.size() - 1)];
            std::string line;
            for (std::size_t j = 0; j < cells.size(); ++j)
                line += cells[j] + std::string(pad[j], ' ');
            expected.push_back(line);
        }
        t.eq(Solution().fullJustify(words, width), expected, label);
    };
    check({"a", "bb", "c", "ddd", "e"}, 9);
    check({"a"}, 1);
    check({"a", "b"}, 2);
    check({"a", "b", "c"}, 3);
    check(std::vector<std::string>(300, std::string(20, 'a')), 100);
    for (int i = 0; i < 350; ++i) {
        int width = t.number(1, 30);
        std::vector<std::string> words(t.number(1, 30));
        for (auto& word : words)
            word = t.word(t.number(1, std::min(width, 12)), "abc,.");
        check(words, width);
    }
    return t.finish();
}
