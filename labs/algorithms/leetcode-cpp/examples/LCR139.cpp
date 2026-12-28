#include "../submit/LCR139.hpp"
#include <iostream>

int main() {

    std::vector<int> actions{2, 4, 3, 0, 5};
    for (int x : Solution().trainingPlan(actions))
        std::cout << x << '\n';
}
