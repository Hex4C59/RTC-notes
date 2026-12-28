#include <iostream>

int left_after(int before, int arrived, int budget) {
    if (before < 0 || arrived < 0 || budget < 0) return -1;
    if (before > 1000000 || arrived > 1000000) return -1;
    const int ready = before + arrived;
    int sent = budget;
    if (ready < budget) sent = ready;
    return ready - sent;
}

int main() {
    std::cout << left_after(2, 4, 3) << '\n';
    std::cout << left_after(1, 0, 3) << '\n';
    std::cout << left_after(-1, 4, 1) << '\n';
}
