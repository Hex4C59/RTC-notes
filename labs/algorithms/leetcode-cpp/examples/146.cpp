#include "../submit/146.hpp"
#include <iostream>

int main() {

    LRUCache cache(2);
    cache.put(4, 40);
    cache.put(7, 70);
    std::cout << cache.get(4) << '\n';
    cache.put(8, 80);
    std::cout << cache.get(7) << '\n';
    std::cout << cache.get(4) << '\n';
}
