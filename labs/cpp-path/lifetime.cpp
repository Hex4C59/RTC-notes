#include <iostream>
#include <stdexcept>

class Slot {
    int id_;
    int& used_;
public:
    Slot(int id, int& used) : id_(id), used_(used) {
        ++used_;
        std::cout << "take=" << id_ << '\n';
    }
    Slot(const Slot&) = delete;
    Slot& operator=(const Slot&) = delete;
    ~Slot() {
        --used_;
        std::cout << "return=" << id_ << '\n';
    }
};

void decode(int& used, bool broken) {
    Slot input(1, used);
    if (broken) throw std::runtime_error("truncated");
    Slot output(2, used);
}

int main() {
    int used = 0;
    for (bool broken : {false, true}) {
        try {
            decode(used, broken);
        } catch (const std::runtime_error& error) {
            std::cout << error.what() << '\n';
        }
        std::cout << "used=" << used << '\n';
    }
}
