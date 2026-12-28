#include "../submit/LCR160.hpp"
#include <iostream>
#include <initializer_list>

int main() {

    MedianFinder stream;
    for (int value : {7, 1, 5, 9, 8}) {
        stream.addNum(value);
        std::cout << stream.findMedian() << '\n';
    }
}
