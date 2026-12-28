#include <vector>

class MyCircularQueue {
    std::vector<int> slots;
    int head = 0;
    int count = 0;
    int capacity;

public:
    MyCircularQueue(int k) : slots(k), capacity(k) {}
    bool enQueue(int value) {
        if (isFull()) return false;
        int index = (head + count) % capacity;
        slots[index] = value;
        ++count;
        return true;
    }
    bool deQueue() {
        if (isEmpty()) return false;
        head = (head + 1) % capacity;
        --count;
        return true;
    }
    int Front() { return isEmpty() ? -1 : slots[head]; }
    int Rear() {
        if (isEmpty()) return -1;
        return slots[(head + count - 1) % capacity];
    }
    bool isEmpty() { return count == 0; }
    bool isFull() { return count == capacity; }
};
