#include "../submit/14.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<std::string> words, std::string expected) {
        auto label = show(words);
        t.eq(Solution().longestCommonPrefix(words), expected, label);
    };
    check({"tap", "tag", "tan"}, "ta");
    check({""}, "");
    check({"be", "b"}, "b");
    check({"a", "b"}, "");
    check({"aa"}, "aa");
    check(std::vector<std::string>(200, std::string(200, 'z')), std::string(200, 'z'));
    for (int trial = 0; trial < 300; ++trial) {
        std::vector<std::string> words(t.number(1, 12));
        auto base = t.word(t.number(0, 8), "abc");
        for (auto& word : words)
            word = base + t.word(t.number(0, 7), "abc");
        std::string candidate = words[0];
        for (auto& word : words)
            while (word.find(candidate) != 0)
                candidate.pop_back();
        check(words, candidate);
    }
    return t.finish();
}
