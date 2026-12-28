#include <deque>
#include <iostream>
#include <vector>

int main() {
    std::vector<int> input{17, 18, 19, 20};
    std::deque<int> waiting;
    for (int id : input) {
        if (waiting.size() == 2) waiting.pop_front();
        waiting.push_back(id);
        std::cout << id << " oldest=" << waiting.front()
                  << " size=" << waiting.size() << '\n';
    }
    while (!waiting.empty()) {
        std::cout << "send=" << waiting.front() << '\n';
        waiting.pop_front();
    }
}
