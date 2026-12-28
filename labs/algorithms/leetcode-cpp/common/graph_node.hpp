#include <vector>
struct Node {
    int val;
    std::vector<Node*> neighbors;
    Node() : val(0) {}
    Node(int value) : val(value) {}
    Node(int value, std::vector<Node*> other) : val(value), neighbors(other) {}
};
