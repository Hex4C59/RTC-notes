#include "../submit/211.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    WordDictionary dict;
    t.require(!dict.search("."), "empty");
    dict.addWord("car");
    dict.addWord("dog");
    dict.addWord("car");
    t.require(dict.search(".og"), "branch");
    t.require(!dict.search("c."), "requires end");
    t.require(dict.search("ca.") && !dict.search("c..s"), "length");
    dict.addWord(std::string(25, 'z'));
    t.require(dict.search(std::string(23, 'z') + ".."), "max length");
    WordDictionary many;
    for (int i = 0; i < 5000; ++i) {
        many.addWord("abc");
        t.require(many.search("a.."), "operations");
    }
    for (int trial = 0; trial < 80; ++trial) {
        WordDictionary current;
        std::vector<std::string> words;
        for (int i = 0; i < 140; ++i) {
            int n = t.number(1, 8);
            auto text = t.word(n, "acdz");
            if (t.number(0, 2) == 0) {
                current.addWord(text);
                words.push_back(text);
                continue;
            }
            for (int j = 0; j < 2; ++j)
                if (t.number(0, 1)) text[t.number(0, n - 1)] = '.';
            bool expected = false;
            for (auto& word : words) {
                if (text.size() != word.size()) continue;
                bool match = true;
                for (int k = 0; k < n; ++k)
                    if (text[k] != '.' && text[k] != word[k]) match = false;
                if (match) expected = true;
            }
            t.eq(current.search(text), expected, show(words) + " ? " + text);
        }
    }
    return t.finish();
}
