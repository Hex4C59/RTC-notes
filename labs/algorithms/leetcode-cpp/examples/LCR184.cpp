#include "../submit/LCR184.hpp"
#include <iostream>

int main() {

    Checkout desk;
    desk.add(4);
    desk.add(8);
    desk.add(8);
    desk.add(3);
    std::cout << desk.get_max() << '\n';
    std::cout << desk.remove() << '\n';
    std::cout << desk.remove() << '\n';
    std::cout << desk.get_max() << '\n';
    std::cout << desk.remove() << '\n';
    std::cout << desk.get_max() << '\n';
}
