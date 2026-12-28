#include "../submit/380.hpp"
#include <iostream>

int main() {

    RandomizedSet items;
    std::cout << std::boolalpha << items.insert(8) << ' ' << items.insert(3) << ' '
              << items.insert(5) << '\n';
    std::cout << items.remove(3) << ' ' << items.remove(5) << '\n';
    std::cout << items.getRandom() << '\n';
}
