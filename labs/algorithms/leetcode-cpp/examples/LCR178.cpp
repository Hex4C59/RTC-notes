#include "../submit/LCR178.hpp"
#include <iostream>

int main() {

    std::vector<int> actions{12, 1, 6, 12, 6, 12, 6};
    std::cout << Solution().trainingPlan(actions) << '\n';
}
