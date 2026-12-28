#include "../submit/49.hpp"
#include "../common/check.hpp"
#include <array>
#include <map>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto normalized = [](std::vector<std::vector<std::string>> groups) {
        for (auto& words : groups)
            std::sort(words.begin(), words.end());
        std::sort(groups.begin(), groups.end());
        return groups;
    };
    auto check = [&](std::vector<std::string> words) {
        const auto label = show(words);
        std::map<std::array<int, 26>, std::vector<std::string>> counts;
        for (const auto& word : words) {
            std::array<int, 26> key{};
            for (char c : word)
                ++key[c - 'a'];
            counts[key].push_back(word);
        }
        std::vector<std::vector<std::string>> expected;
        for (auto& item : counts)
            expected.push_back(item.second);
        t.eq(normalized(Solution().groupAnagrams(words)), normalized(expected), label);
    };
    check({"tea", "bat", "eat", "tab", "tea"});
    check({""});
    check({"a", "aa", "aa", ""});
    check({"ab", "ab", "ba"});
    check(std::vector<std::string>(10000, std::string(100, 'y')));
    for (int i = 0; i < 250; ++i) {
        std::vector<std::string> words(t.number(1, 35));
        for (auto& word : words)
            word = t.word(t.number(0, 6), "abcd");
        check(words);
    }
    return t.finish();
}
