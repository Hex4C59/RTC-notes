#include "../common/guess.hpp"
#include "../submit/374.hpp"
#include <iostream>

int main() {

    local_game::reset(12, 8);
    std::cout << Solution().guessNumber(12) << '\n';
    std::cout << local_game::calls << '\n';
}
