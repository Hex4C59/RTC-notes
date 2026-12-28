#include <array>
#include <deque>
#include <string>

class WordDictionary {
    struct Node {
        std::array<int, 26> child{};
        bool ends = false;
    };
    std::deque<Node> nodes;
    bool match(int current, const std::string& word, std::size_t index) const {
        if (index == word.size()) return nodes[current].ends;
        char letter = word[index];
        if (letter != '.') {
            int next = nodes[current].child[letter - 'a'];
            return next != 0 && match(next, word, index + 1);
        }
        for (int next : nodes[current].child) {
            if (next != 0 && match(next, word, index + 1)) return true;
        }
        return false;
    }

public:
    WordDictionary() { nodes.emplace_back(); }
    void addWord(std::string word) {
        int current = 0;
        for (char letter : word) {
            int slot = letter - 'a';
            if (nodes[current].child[slot] == 0) {
                int next = static_cast<int>(nodes.size());
                nodes.emplace_back();
                nodes[current].child[slot] = next;
            }
            current = nodes[current].child[slot];
        }
        nodes[current].ends = true;
    }
    bool search(std::string word) { return match(0, word, 0); }
};
