#include "../submit/622.hpp"
#include <iostream>

int main() {

    MyCircularQueue queue(3);
    queue.enQueue(7);
    queue.enQueue(8);
    queue.enQueue(9);
    std::cout << std::boolalpha << queue.enQueue(4) << '\n';
    queue.deQueue();
    queue.enQueue(4);
    std::cout << queue.Front() << ' ' << queue.Rear() << ' ' << queue.isFull() << '\n';
}
