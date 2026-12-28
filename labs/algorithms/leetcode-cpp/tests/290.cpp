#include "../submit/290.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string shape, std::vector<std::string> words) {
        bool ok = shape.size() == words.size();
        if (ok)
            for (std::size_t i = 0; i < words.size(); ++i)
                for (std::size_t j = 0; j < i; ++j)
                    if ((shape[i] == shape[j]) != (words[i] == words[j])) ok = false;
        std::string line = words[0];
        for (std::size_t i = 1; i < words.size(); ++i)
            line += " " + words[i];
        t.eq(Solution().wordPattern(shape, line), ok, shape + " " + line);
    };
    check("aba", {"sun", "sea", "sun"});
    check("a", {"x"});
    check("aa", {"x", "y"});
    check("ab", {"x", "x"});
    check("a", {"x", "y"});
    check("ab", {"x"});
    check(std::string(300, 'z'), std::vector<std::string>(300, "abcdefghi"));
    check("b", {std::string(3000, 'b')});
    std::vector<std::string> dict{"hi", "me", "we"};
    for (int i = 0; i < 400; ++i) {
        auto shape = t.word(t.number(1, 12), "abc");
        std::vector<std::string> words;
        for (char c : shape)
            words.push_back(dict[c - 'a']);
        check(shape, words);
        words[t.number(0, static_cast<int>(words.size()) - 1)] = dict[t.number(0, 2)];
        check(shape, words);
    }
    return t.finish();
}
