#include "../submit/295.hpp"
#include <iostream>

int main() {
    MedianFinder stream;
    for (int value : {5, 2, 8, 3}) {
        stream.addNum(value);
        std::cout << stream.findMedian() << '\n';
    }
}
