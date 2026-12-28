#pragma once
#include <string>

// One synthetic, interleaved, signed 16-bit stereo endpoint. Units are audio frames.
struct Event { std::string kind; int session; int a; int b; };
struct Observation {
    std::string action;
    int space = 0;
    int queued = 0;
    int bytes_copied = 0;
    int silent = 0;  // inserted by this write or missing during this tick
    long long played_content = 0;
    int acquired = 0;
    int returned = 0;
};
