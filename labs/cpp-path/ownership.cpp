#include <iostream>
#include <memory>
#include <utility>
#include <vector>

struct Pixels {
    std::vector<int> data;
    explicit Pixels(int first) : data{first, 42} {}
};

int main() {
    auto owner = std::make_unique<Pixels>(7);
    Pixels independent = *owner;
    independent.data[0] = 9;
    std::cout << "copy=" << independent.data[0] << " source=" << owner->data[0] << '\n';

    auto destination = std::move(owner);
    std::cout << "moved=" << (owner == nullptr) << '\n';
    std::shared_ptr<const Pixels> a(std::move(destination));
    auto b = a;
    std::weak_ptr<const Pixels> monitor = a;
    a.reset();
    if (auto hold = monitor.lock()) std::cout << "kept=" << hold->data[0] << '\n';
    b.reset();
    std::cout << "expired=" << monitor.expired() << '\n';
}
