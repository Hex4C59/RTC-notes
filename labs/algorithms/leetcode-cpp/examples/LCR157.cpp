#include "../submit/LCR157.hpp"
#include <iostream>

int main() {

    for (const auto& order : Solution().goodsOrder("aba"))
        std::cout << order << '\n';
}
