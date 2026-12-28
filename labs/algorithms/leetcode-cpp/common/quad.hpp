struct Node {
    bool val, isLeaf;
    Node* topLeft;
    Node* topRight;
    Node* bottomLeft;
    Node* bottomRight;
    Node(bool value = false, bool leaf = false, Node* a = nullptr, Node* b = nullptr,
         Node* c = nullptr, Node* d = nullptr)
        : val(value), isLeaf(leaf), topLeft(a), topRight(b), bottomLeft(c), bottomRight(d) {
    }
};
