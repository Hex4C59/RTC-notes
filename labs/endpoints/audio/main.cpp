#ifdef PRACTICE
#include "start.hpp"
#else
#include "answer.hpp"
#endif
#include <iostream>
int main() {
    Output device;
    Event e{};
    while (std::cin >> e.kind >> e.session >> e.a >> e.b) {
        const auto v = device.run(e);
        std::cout << v.action << ' ' << v.space << ' ' << v.queued << ' '
                  << v.bytes_copied << ' ' << v.silent << ' ' << v.played_content
                  << ' ' << v.acquired << ' ' << v.returned << '\n';
    }
    return std::cin.eof() ? 0 : 2;
}
