#include <functional>
#include <iostream>
#include <memory>
#include <utility>
#include <vector>

struct Sink {
    virtual void show(int id) = 0;
    virtual ~Sink() = default;
};
struct Screen final : Sink {
    void show(int id) override { std::cout << "frame=" << id << '\n'; }
};

template<class T>
bool newer(T value, T last) {
    return value > last;
}

std::function<void(int)> schedule(std::weak_ptr<Sink> window, int generation, int id) {
    return [window = std::move(window), generation, id](int current) {
        if (current != generation) {
            std::cout << "old=" << id << '\n';
            return;
        }
        if (auto sink = window.lock()) sink->show(id);
        else std::cout << "closed=" << id << '\n';
    };
}

int main() {
    auto screen = std::make_shared<Screen>();
    auto first = schedule(screen, 7, 100);
    auto next = schedule(screen, 8, 101);
    if (newer(8, 7)) first(8);
    next(8);
    screen.reset();
    next(8);
}
