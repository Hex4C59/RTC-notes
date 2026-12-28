#include "../submit/LCR173.hpp"
#include <iostream>

int main() {
    std::vector<int> values{0, 1, 3, 4, 5, 6};
    std::cout << std::boolalpha << Solution().takeAttendance(values) << '\n';
}
