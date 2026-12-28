// Two different visiting orders. Only the small model reports misses.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

struct Cache {
    int entries;
    int misses = 0;
    std::vector<int> recent;
    void read(int address) {
        const int block = address / 4; // only this toy model has four-byte blocks
        auto it = std::find(recent.begin(), recent.end(), block);
        if (it == recent.end()) {
            ++misses;
            if (static_cast<int>(recent.size()) == entries) recent.erase(recent.begin());
        } else recent.erase(it);
        recent.push_back(block);
    }
};
template <bool byRow, class Function>
void walk(int width, int height, Function read) {
    for (int outer = 0; outer < (byRow ? height : width); ++outer)
        for (int inner = 0; inner < (byRow ? width : height); ++inner)
            read(byRow ? outer * width + inner : inner * width + outer);
}
template <bool byRow>
static double one(std::vector<std::uint8_t>& pixels, int width, int height,
                  std::uint64_t expected) {
    std::uint64_t sum = 0;
    auto start = std::chrono::steady_clock::now();
    walk<byRow>(width, height, [&](int pos) { sum += pixels[pos]; });
    auto end = std::chrono::steady_clock::now();
    if (sum != expected) throw std::runtime_error("checksum mismatch");
    return std::chrono::duration<double, std::micro>(end - start).count();
}
int main(int argc, char** argv) {
    int width = 2048;
    if (argc == 2) {
        const std::string arg = argv[1];
        if (arg == "2051") width = 2051;
        else if (arg == "32") width = 32;
        else if (arg != "2048") return 2;
    }
    for (int capacity : {2,8}) {
        Cache a{capacity,0,{}}, b{capacity,0,{}};
        walk<true>(8, 8, [&](int pos) { a.read(pos); });
        walk<false>(8, 8, [&](int pos) { b.read(pos); });
        std::cout << "model blocks=" << capacity << " row_misses=" << a.misses
                  << " column_misses=" << b.misses << '\n';
        if (a.misses != 16 || b.misses != (capacity==2 ? 64 : 16)) return 1;
    }
    const int height = 2048;
    std::vector<std::uint8_t> pixels(width * height);
    std::uint64_t sum = 0;
    for (int i = 0; i < width * height; ++i) {
        pixels[i] = static_cast<std::uint8_t>((i * 13 + 3) % 251);
        sum += pixels[i];
    }
    std::vector<double> row, column;
    for (int i = 0; i < 8; ++i) {
        auto byRow=[&] { return one<true>(pixels, width, height, sum); };
        auto byColumn=[&] { return one<false>(pixels, width, height, sum); };
        double a, b;
        if (i % 2) { a = byRow(); b = byColumn(); }
        else { b = byColumn(); a = byRow(); }
        if (i == 0) continue;
        row.push_back(a);
        column.push_back(b);
        std::cout << "round=" << i << " row_us=" << a << " column_us=" << b << '\n';
    }
    std::sort(row.begin(),row.end());
    std::sort(column.begin(),column.end());
    std::cout << "width=" << width << " height=" << height << " checksum=" << sum
              << " median_row_us=" << row[3] << " median_column_us=" << column[3] << '\n';
}
