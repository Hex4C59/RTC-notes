#include "../submit/LCR180.hpp"
#include <iostream>

int main() {

    for (const auto& group : Solution().fileCombination(9)) {
        for (int id : group)
            std::cout << '[' << id << ']';
        std::cout << '\n';
    }
}
