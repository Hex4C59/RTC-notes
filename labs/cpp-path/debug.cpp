#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

int lookup(const std::vector<int>& frames, std::size_t index) {
    return frames.at(index);
}

int main(int argc, char** argv) {
    const std::vector<int> frames{12, 13};
    const bool broken = argc == 2 && std::string(argv[1]) == "bad";
    try {
        int id = lookup(frames, broken ? 2 : 1);
        std::cout << "id=" << id << '\n';
    } catch (const std::out_of_range&) {
        std::cerr << "index outside [0,2)\n";
        return 2;
    }
}
