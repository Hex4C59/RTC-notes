#pragma once
#include <array>
#include <cstddef>
#include <cstdint>
#include <memory>

struct Picture {
    int id = -1;
    int slot = -1;
    std::array<unsigned char, 4096> bytes{};
};
using Lease = std::shared_ptr<const Picture>;

inline void fill(Picture& frame, int id, int slot) noexcept {
    frame.slot = slot;
    frame.id = id;
    frame.bytes.fill(static_cast<unsigned char>(id % 251));
}
