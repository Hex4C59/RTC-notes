#include "../submit/438.hpp"
#include <iostream>

int main() {
    for (int index : Solution().findAnagrams("abbab", "ab"))
        std::cout << index << '\n';
}
