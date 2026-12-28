#include "../submit/LCR125.hpp"
#include <iostream>

int main() {

    CQueue library;
    library.appendTail(4);
    library.appendTail(8);
    std::cout << library.deleteHead() << '\n';
    library.appendTail(6);
    std::cout << library.deleteHead() << '\n';
    std::cout << library.deleteHead() << '\n';
    std::cout << library.deleteHead() << '\n';
}
