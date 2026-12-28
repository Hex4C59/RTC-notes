#include "../submit/30.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string text, std::vector<std::string> words) {
        auto sorted = words;
        std::sort(sorted.begin(), sorted.end());
        std::size_t w = words[0].size();
        std::vector<int> expected;
        for (std::size_t i = 0; i + words.size() * w <= text.size(); ++i) {
            std::vector<std::string> group;
            for (std::size_t j = 0; j < words.size(); ++j)
                group.push_back(text.substr(i + j * w, w));
            std::sort(group.begin(), group.end());
            if (group == sorted) expected.push_back(static_cast<int>(i));
        }
        auto label = show(text) + " " + show(words);
        auto result = Solution().findSubstring(text, words);
        std::sort(result.begin(), result.end());
        t.eq(result, expected, label);
    };
    check("xabcdcdab", {"ab", "cd"});
    check("a", {"a"});
    check("a", {"aa"});
    check("aaaaaa", {"aa", "aa"});
    check("catdogdog", {"cat", "cat"});
    check("abcab", {"ab", "ca"});
    std::vector<std::string> many(5000, "aa");
    t.eq(Solution().findSubstring(std::string(10000, 'a'), many), std::vector<int>{0},
         "one very long match");
    for (int trial = 0; trial < 480; ++trial) {
        int w = t.number(1, 4);
        std::vector<std::string> words(t.number(1, 5));
        auto text = t.word(t.number(1, 20), "ab");
        for (auto& word : words) {
            word = t.word(w, "ab");
            if (trial % 2 == 0) text += word;
        }
        check(text, words);
    }
    return t.finish();
}
