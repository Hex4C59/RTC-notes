#include "chosen.hpp"
#include <algorithm>
#include <iostream>
#include <string>

static void show(const Result& result) {
    for (const auto& chunk : result) {
        std::cout << "block " << chunk.first;
        for (auto value : chunk.values) std::cout << ' ' << value;
        std::cout << '\n';
    }
}

int main() {
    std::ios::sync_with_stdio(false);
    unsigned rate, channels;
    if (!(std::cin >> rate >> channels)) return 2;
    try {
        Blocks blocks(rate, channels);
        std::string cmd;
        while (std::cin >> cmd) {
            if (cmd == "finish") {
                show(blocks.finish());
            } else if (cmd == "push") {
                unsigned size = 0;
                if (!(std::cin >> size) || size > 200000) return 3;
                std::vector<Sample> samples(size);
                for (auto& v : samples) if (!(std::cin >> v)) return 4;
                try {
                    auto result = blocks.push(samples);
                    std::fill(samples.begin(), samples.end(), 0);
                    show(result);
                } catch (const std::invalid_argument&) {
                    std::cout << "invalid\n";
                } catch (const std::logic_error&) {
                    std::cout << "closed\n";
                }
            } else {
                return 5;
            }
            std::cout << "done\n";
        }
    } catch (const std::invalid_argument&) {
        std::cout << "format\n";
    }
}
