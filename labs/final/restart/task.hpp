#pragma once
#include <cstdint>
#include <string>
#include <vector>
struct Entry {
    std::int64_t pts_ms, bytes;
    bool restartable; // self-contained refresh with the matching configuration
};
struct Pick {
    std::string code; // close, wait or resume
    int first, removed;
    std::int64_t held, pending;
};
Pick restart(std::int64_t cap, std::int64_t sent, std::int64_t min_pts_ms,
             const std::vector<Entry>& entries);
