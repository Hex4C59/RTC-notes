#include <array>
#include <deque>
#include <string>
#include <vector>

class Solution {

    struct Node {
        std::array<int, 26> child{};
        int wordIndex = -1;
    };
    void search(std::vector<std::vector<char>>& board, int r, int c, int current,
                std::deque<Node>& nodes, const std::vector<std::string>& words,
                std::vector<std::string>& result) {
        if (r < 0 || r >= static_cast<int>(board.size()) || c < 0 ||
            c >= static_cast<int>(board[0].size()))
            return;
        char letter = board[r][c];
        if (letter == '#') return;
        int next = nodes[current].child[letter - 'a'];
        if (next == 0) return;
        int id = nodes[next].wordIndex;
        if (id != -1) {
            result.push_back(words[id]);
            nodes[next].wordIndex = -1;
        }
        board[r][c] = '#';
        search(board, r - 1, c, next, nodes, words, result);
        search(board, r + 1, c, next, nodes, words, result);
        search(board, r, c - 1, next, nodes, words, result);
        search(board, r, c + 1, next, nodes, words, result);
        board[r][c] = letter;
    }

public:
    std::vector<std::string> findWords(std::vector<std::vector<char>>& board,
                                       std::vector<std::string>& words) {

        std::deque<Node> nodes(1);
        for (int id = 0; id < static_cast<int>(words.size()); ++id) {
            int current = 0;
            for (char letter : words[id]) {
                int slot = letter - 'a';
                if (nodes[current].child[slot] == 0) {
                    int next = static_cast<int>(nodes.size());
                    nodes.emplace_back();
                    nodes[current].child[slot] = next;
                }
                current = nodes[current].child[slot];
            }
            nodes[current].wordIndex = id;
        }
        std::vector<std::string> result;
        for (int r = 0; r < static_cast<int>(board.size()); ++r) {
            for (int c = 0; c < static_cast<int>(board[0].size()); ++c) {
                search(board, r, c, 0, nodes, words, result);
            }
        }
        return result;
    }
};
