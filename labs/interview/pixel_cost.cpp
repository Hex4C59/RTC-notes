// C++17. A third control for labs/cpp-path/profile.cpp. No media or devices needed.
// The timed section ends when read-only pointers have been handed to all viewers.
// Verification is deliberately outside that section. No viewer keeps a pointer afterwards.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Byte = std::uint8_t;
using Bytes = std::vector<Byte>;
using Clock = std::chrono::steady_clock;
constexpr int pixels = 320 * 180;
enum class Mode { allocate, prepared, grouped };

static void convert(const Bytes& src, Bytes& dst, bool invert) {
    for (int i = 0; i < pixels; ++i) {
        int level = std::clamp<int>(src[i], 16, 235) - 16;
        int plain = (level * 255 + 109) / 219;
        dst[i] = static_cast<Byte>(invert ? 255 - plain : plain);
    }
}

// Independent reference. A tiny table uses floating-point rounding for this 8-bit example.
static Bytes expected(const Bytes& src, bool invert) {
    std::array<Byte, 256> table{};
    for (int b = 0; b <= 255; ++b) {
        const int result = static_cast<int>(std::lround(std::clamp((b - 16) / 219.0, 0.0, 1.0) * 255));
        table[b] = static_cast<Byte>(invert ? 255 - result : result);
    }
    Bytes out(pixels);
    for (int i = 0; i < pixels; ++i) out[i] = table[src[i]];
    return out;
}

static void run(Mode mode, int viewers, int frames, bool mixed, bool wrong) {
    const int groups = mixed && viewers > 1 ? 2 : 1;
    int slots = mode == Mode::grouped ? groups : viewers;
    std::vector<Bytes> storage(slots);
    if (mode != Mode::allocate) {
        for (auto& dst : storage) dst.resize(pixels);
    }
    std::vector<const Bytes*> handoff(viewers);
    Bytes input(pixels);
    for (int i = 0; i < pixels; ++i) input[i] = static_cast<Byte>(i);
    std::uint64_t calls = 0, checksum = 0, ns = 0;

    for (int f = 0; f < frames; ++f) {
        input[f % pixels] = static_cast<Byte>(f / 3);
        const auto start = Clock::now();
        // A: construct a fresh destination per viewer. B: keep each destination.
        // C: share a completed result only with viewers who need identical processing.
        for (int k = 0; k < slots; ++k) {
            if (mode == Mode::allocate) storage[k] = Bytes(pixels);
            convert(input, storage[k], mixed && k % 2 != 0);
            ++calls;
        }
        for (int v = 0; v < viewers; ++v) {
            const int group = wrong ? 0 : v % groups;
            handoff[v] = &storage[mode == Mode::grouped ? group : v];
        }
        ns += std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() - start).count();

        const Bytes normal = expected(input, false);
        const Bytes inverse = mixed ? expected(input, true) : Bytes{};
        for (int v = 0; v < viewers; ++v) {
            const Bytes& want = mixed && v % 2 != 0 ? inverse : normal;
            if (*handoff[v] != want) {
                throw std::runtime_error("pixel mismatch frame=" + std::to_string(f)
                                         + " viewer=" + std::to_string(v));
            }
            checksum += (*handoff[v])[(f + v) % pixels];
        }
    }
    const char* label = mode == Mode::allocate ? "allocate" :
                        mode == Mode::prepared ? "prepared" : "grouped";
    std::cout << label << " viewers=" << viewers << " frames=" << frames << " groups=" << groups
              << " calls=" << calls << " checksum=" << checksum
              << " work_us_per_frame=" << static_cast<double>(ns) / frames / 1000 << '\n';
}

int main(int argc, char** argv) {
    try {
        int viewers = argc > 1 ? std::stoi(argv[1]) : 8;
        int frames = argc > 2 ? std::stoi(argv[2]) : 600;
        bool reverse = false, mixed = false, wrong = false;
        for (int i = 3; i < argc; ++i) {
            std::string option = argv[i];
            if (option == "--reverse") reverse = true;
            else if (option == "--groups") mixed = true;
            else if (option == "--wrong-key") mixed = wrong = true;
            else throw std::invalid_argument("unknown option");
        }
        if (viewers < 1 || viewers > 32 || frames < 1 || frames > 4000 || (wrong && viewers < 2))
            throw std::invalid_argument("viewers 1..32, frames 1..4000, fault requires two viewers");
        std::array<Mode, 3> order{Mode::allocate, Mode::prepared, Mode::grouped};
        if (reverse) std::reverse(order.begin(), order.end());
        for (Mode mode : order) run(mode, viewers, frames, mixed, wrong);
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "FAIL " << error.what() << '\n';
        return 1;
    }
}
