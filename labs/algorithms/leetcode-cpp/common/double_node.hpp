// Binary search tree on entry. On return left/right are previous/next links.
class Node {
public:
    int val;
    Node* left;
    Node* right;

    Node() : val(0), left(nullptr), right(nullptr) {}
    Node(int value) : val(value), left(nullptr), right(nullptr) {}
    Node(int value, Node* smaller, Node* larger) : val(value), left(smaller), right(larger) {}
};
