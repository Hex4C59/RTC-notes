#include "../submit/208.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Trie dict;
    t.require(!dict.startsWith("c"), "empty");
    dict.insert("cat");
    t.require(!dict.search("ca"), "ca is not complete");
    t.require(dict.startsWith("ca"), "ca prefix");
    dict.insert("ca");
    t.require(dict.search("ca") && dict.search("cat"), "both");
    dict.insert("car");
    dict.insert("cat");
    t.require(dict.search("car") && !dict.startsWith("bat"), "branches");
    std::string big(2000, 'z');
    Trie many;
    many.insert(big);
    t.require(many.search(big), "length 2000");
    for (int i = 0; i < 29998; ++i)
        t.require(many.startsWith("zz"), "many queries");
    for (int trial = 0; trial < 90; ++trial) {
        Trie trie;
        std::vector<std::string> saved;
        for (int step = 0; step < 160; ++step) {
            auto text = t.word(t.number(1, 7), "abcz");
            int op = t.number(0, 2);
            if (op == 0) {
                saved.push_back(text);
                trie.insert(text);
            } else if (op == 1) {
                bool present = std::find(saved.begin(), saved.end(), text) != saved.end();
                t.eq(trie.search(text), present, show(saved) + " search " + text);
            } else {
                bool found = false;
                for (auto& word : saved)
                    if (word.compare(0, text.size(), text) == 0) found = true;
                t.eq(trie.startsWith(text), found, show(saved) + " prefix " + text);
            }
        }
    }
    return t.finish();
}
