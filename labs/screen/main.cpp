#ifdef PRACTICE
#include "start.hpp"
#else
#include "answer.hpp"
#endif
#include <iostream>
#include <set>

static int id(const std::optional<Image>& image) {
    return image ? image->id : 0;
}

int main() try {
    State state;
    Source source;
    int last = -1;
    Event e{};
    const std::set<std::string> kinds{
        "open", "frame", "pointer", "bad-copy", "lost", "timeout", "begin", "end", "stop"
    };
    std::cout << "ms,event,action,epoch,ready,working,replaced,acquired,released,output,pixels\n";
    while (std::cin >> e.time_ms) {
        if (!(std::cin >> e.kind >> e.id) || !kinds.count(e.kind) ||
            e.time_ms < last || e.time_ms < 0 || e.id < 1 || e.id > 1000000) {
            std::cerr << "invalid input\n";
            return 2;
        }
        last = e.time_ms;
        const Result r = step(state, source, e);
        std::cout << e.time_ms << ',' << e.kind << ',' << r.action << ','
                  << state.epoch << ',' << id(state.ready) << ',' << id(state.working) << ','
                  << state.replaced << ',' << source.acquired << ',' << source.returned
                  << ',' << id(r.output) << ',';
        if (r.output) {
            for (auto b : r.output->pixels) std::cout << static_cast<int>(b) << '-';
        }
        std::cout << '\n';
        if (source.held || source.acquired != source.returned) {
            std::cerr << "a successful acquire needs one release\n";
            return 1;
        }
    }
    if (!std::cin.eof()) return 2;
    return 0;
} catch (const std::exception& e) {
    std::cerr << e.what() << '\n';
    return 1;
}
