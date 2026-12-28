#include <iostream>
#include <mutex>
#include <thread>
#include <vector>

int main() {
    // A deterministic illustration of a lost update, with no actual data race.
    int total = 0;
    int read_a = total;
    int read_b = total;
    total = read_a + 1;
    total = read_b + 1;
    std::cout << "interleaving=" << total << '\n';

    int used = 0;
    int accepted = 0;
    std::mutex mu;
    auto claim = [&] {
        std::lock_guard<std::mutex> guard(mu);
        if (used == 0) {
            used = 1;
            ++accepted;
        }
    };
    std::thread one(claim);
    std::thread two(claim);
    one.join();
    two.join();
    std::cout << "accepted=" << accepted << " used=" << used << '\n';
}
