#pragma once
#include <cstddef>
#include <cstdint>
#include <vector>

// One round. The same stable slot numbers are used across calls.
using Bytes = std::int64_t;
struct Plan {
    std::size_t cursor = 0;
    Bytes unused = 0;
    Bytes discarded = 0;
    std::vector<Bytes> sent;
    std::vector<Bytes> remaining;
};
Plan schedule(std::size_t cursor, Bytes quantum, Bytes budget,
              const std::vector<Bytes>& waiting, const std::vector<Bytes>& allowance);
