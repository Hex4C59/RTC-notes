#include <array>
#include <deque>
#include <string>

class Trie {
    struct Node {
        std::array<int, 26> child{};
        bool ends = false;
    };
    std::deque<Node> nodes;
    int walk(const std::string& text) const {
        int current = 0;
        for (char letter : text) {
            int next = nodes[current].child[letter - 'a'];
            if (next == 0) return -1;
            current = next;
        }
        return current;
    }

public:
    Trie() { nodes.emplace_back(); }
    void insert(std::string word) {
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
    bool search(std::string word) {
        int last = walk(word);
        return last != -1 && nodes[last].ends;
    }
    bool startsWith(std::string prefix) { return walk(prefix) != -1; }
};
