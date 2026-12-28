#pragma once
#include <cstdint>
#include <stdexcept>
#include <vector>

using Sample = std::int16_t;
struct Chunk {
    std::uint64_t first;  // time position in samples per channel, starting at 0
    std::vector<Sample> values;  // owns the interleaved copies
};
using Result = std::vector<Chunk>;

// Implement class Blocks in one header:
// Blocks(unsigned rate, unsigned channels)   16000 or 48000 Hz, mono or stereo
// Result push(const std::vector<Sample>& input)   borrowed until return
// Result finish()   once for the short tail, further calls give {}
// Reject incomplete channel groups before taking any data (invalid_argument).
// A push after finish must throw logic_error, even if the input is empty.
