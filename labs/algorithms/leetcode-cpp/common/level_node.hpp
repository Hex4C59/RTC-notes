struct Node {
    int val;
    Node* left;
    Node* right;
    Node* next;

    explicit Node(int value = 0, Node* first = nullptr, Node* second = nullptr,
                  Node* neighbor = nullptr)
        : val(value), left(first), right(second), next(neighbor) {}
};
