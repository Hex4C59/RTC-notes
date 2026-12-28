#include "../submit/1109.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> records{{1, 3, 4}, {2, 4, 2}, {3, 3, 5}};
    for (int seats : Solution().corpFlightBookings(records, 4))
        std::cout << seats << '\n';
}
